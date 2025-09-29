from fastapi import FastAPI, Request, BackgroundTasks
from fastapi.responses import FileResponse
from twilio.jwt.access_token import AccessToken
from twilio.jwt.access_token.grants import VideoGrant
import os, requests, time, json
from pathlib import Path
from google.cloud import storage
from supabase import create_client

app = FastAPI()

# Twilio credentials
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_SID")
TWILIO_API_KEY = os.getenv("TWILIO_API_KEY_SID")
TWILIO_API_SECRET = os.getenv("TWILIO_API_KEY_SECRET")

# AssemblyAI + GCS
ASSEMBLYAI_API_KEY = os.getenv("ASSEMBLYAI_API_KEY")
VAULTS_BUCKET = os.getenv("GCP_VAULTS_BUCKET", "psy-vaults-drwellingtonplatform")
storage_client = storage.Client()

# Supabase client
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_ANON_KEY")
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# -----------------------------
# Token endpoint
# -----------------------------
@app.post("/v1/twilio/token")
async def get_token(req: Request):
    body = await req.json()
    room = body.get("room", "demo-room")
    identity = body.get("identity", "guest")

    token = AccessToken(
        TWILIO_ACCOUNT_SID,
        TWILIO_API_KEY,
        TWILIO_API_SECRET,
        identity=identity
    )
    token.add_grant(VideoGrant(room=room))
    return {"token": token.to_jwt()}

# -----------------------------
# Serve custom video page
# -----------------------------
@app.get("/custom-video")
async def serve_custom_video():
    return FileResponse(Path(__file__).parent / "custom-video.html")

# -----------------------------
# Recording webhook
# -----------------------------
@app.post("/recording-webhook")
async def recording_webhook(request: Request, background_tasks: BackgroundTasks):
    data = await request.json()
    recording_sid = data.get("RecordingSid")
    room_sid = data.get("RoomSid")

    if not recording_sid or not room_sid:
        return {"status": "ignored", "reason": "missing SIDs"}

    # Twilio recording media URL
    media_url = f"https://video.twilio.com/v1/Rooms/{room_sid}/Recordings/{recording_sid}/Media"

    background_tasks.add_task(run_transcription_pipeline, room_sid, recording_sid, media_url)
    return {"status": "received"}

# -----------------------------
# Background transcription
# -----------------------------
def run_transcription_pipeline(room_sid, recording_sid, audio_url):
    headers = {"authorization": ASSEMBLYAI_API_KEY, "content-type": "application/json"}
    resp = requests.post("https://api.assemblyai.com/v2/transcript",
                         headers=headers,
                         json={"audio_url": audio_url})
    resp.raise_for_status()
    transcript_id = resp.json()["id"]

    while True:
        r = requests.get(f"https://api.assemblyai.com/v2/transcript/{transcript_id}", headers=headers)
        r.raise_for_status()
        data = r.json()
        if data["status"] == "completed":
            break
        elif data["status"] == "error":
            raise RuntimeError(data["error"])
        time.sleep(10)

    # Save to GCS
    blob_path = f"sessions/{room_sid}/recordings/{recording_sid}/transcript.json"
    bucket = storage_client.bucket(VAULTS_BUCKET)
    blob = bucket.blob(blob_path)
    blob.upload_from_string(json.dumps(data, indent=2), content_type="application/json")

    # Lookup session in Supabase by room name
    session = supabase.table("sessions").select("*").eq("room", room_sid).execute()
    if session.data:
        sess = session.data[0]
        user_id = sess.get("user_id")
        therapist_id = sess.get("therapist_id")
        session_id = sess.get("id")
    else:
        user_id = therapist_id = session_id = None

    # Insert metadata into Supabase transcripts table
    file_url = f"gs://{VAULTS_BUCKET}/{blob_path}"
    supabase.table("transcripts").insert({
        "user_id": user_id,
        "therapist_id": therapist_id,
        "session_id": session_id,
        "room_sid": room_sid,
        "recording_sid": recording_sid,
        "file_url": file_url,
        "summary": data.get("text", "")[:500],  # first 500 chars as summary
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ")
    }).execute()

    print(f"✅ Transcript saved to {file_url} and indexed in Supabase")
if __name__ == "__main__":
    import uvicorn, os
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("video_backend:app", host="0.0.0.0", port=port)
