import os, time, json, requests
from google.cloud import storage




ASSEMBLYAI_API_KEY = os.getenv("ASSEMBLYAI_API_KEY")
VAULTS_BUCKET = os.getenv("GCP_VAULTS_BUCKET", "psy-vaults-drwellingtonplatform")

storage_client = storage.Client()

def transcribe_and_vault(patient_id, session_id, audio_url):
    headers = {"authorization": ASSEMBLYAI_API_KEY, "content-type": "application/json"}

    # Start transcription
    resp = requests.post("https://api.assemblyai.com/v2/transcript",
                         headers=headers,
                         json={"audio_url": audio_url})
    resp.raise_for_status()
    transcript_id = resp.json()["id"]

    # Poll until ready
    while True:
        r = requests.get(f"https://api.assemblyai.com/v2/transcript/{transcript_id}", headers=headers)
        r.raise_for_status()
        data = r.json()
        if data["status"] == "completed":
            break
        elif data["status"] == "error":
            raise RuntimeError(data["error"])
        time.sleep(10)

    # Save to CMEK bucket
    bucket = storage_client.bucket(VAULTS_BUCKET)
    blob = bucket.blob(f"patients/{patient_id}/sessions/{session_id}/transcript.json")
    blob.upload_from_string(json.dumps(data, indent=2), content_type="application/json")

    return f"Transcript saved to {blob.name}"

if __name__ == "__main__":
    print(transcribe_and_vault("p123", "s456", "https://example.com/audio.mp3"))
