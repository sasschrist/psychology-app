import os
from twilio.rest import Client

def send_sms(to_number: str, message: str) -> str:
    sid = os.getenv("TWILIO_ACCOUNT_SID") or os.getenv("TWILIO_SID")
    token = os.getenv("TWILIO_AUTH_TOKEN") or os.getenv("TWILIO_AUTH")
    from_number = os.getenv("TWILIO_FROM_NUMBER", "+15005550006")
    if not (sid and token and from_number and to_number):
        return ""
    client = Client(sid, token)
    msg = client.messages.create(to=to_number, from_=from_number, body=message)
    return getattr(msg, "sid", "") or ""
