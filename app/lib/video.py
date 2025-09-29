import os
import requests

def fetch_twilio_token(room: str, identity: str) -> str:
    api = os.getenv("EXTERNAL_URL", "http://localhost:8000").rstrip("/")
    if not api:
        return ""
    try:
        r = requests.post(f"{api}/v1/twilio/token", json={"room": room, "identity": identity}, timeout=20)
        r.raise_for_status()
        return (r.json() or {}).get("token", "")
    except Exception:
        return ""

def prebuilt_iframe_html(token: str) -> str:
    if not token:
        return ""
    return f"""
<!DOCTYPE html>
<html>
  <body style='margin:0;padding:0;height:100%'>
    <script src='https://media.twiliocdn.com/sdk/js/video-prebuilt.js'></script>
    <div id='app' style='height:100vh;width:100vw'></div>
    <script>
      Twilio.Video.Prebuilt.createVideoApp("{token}", {{ theme: "light", audio: true, video: true, chat: true, screenshare: true }}).mount("#app");
    </script>
  </body>
</html>
"""
