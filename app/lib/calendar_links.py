import urllib.parse
from datetime import datetime, timezone

def _fmt(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

def google_calendar_url(title: str, start: datetime, end: datetime, details: str = "", location: str = "") -> str:
    base = "https://calendar.google.com/calendar/render"
    params = {
        "action": "TEMPLATE",
        "text": title,
        "dates": f"{_fmt(start)}/{_fmt(end)}",
        "details": details,
        "location": location,
        "sf": "true",
        "output": "xml",
    }
    return f"{base}?{urllib.parse.urlencode(params)}"

def outlook_calendar_url(title: str, start: datetime, end: datetime, details: str = "", location: str = "") -> str:
    base = "https://outlook.live.com/calendar/0/deeplink/compose"
    params = {
        "path": "/calendar/action/compose",
        "rru": "addevent",
        "subject": title,
        "body": details,
        "startdt": start.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "enddt": end.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "location": location,
    }
    return f"{base}?{urllib.parse.urlencode(params)}"

def ics_content(title: str, start: datetime, end: datetime, details: str = "", location: str = "") -> str:
    dtstamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    dtstart = _fmt(start)
    dtend = _fmt(end)
    return f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//Psychology Sessions//EN
BEGIN:VEVENT
UID:{dtstamp}@psychology-sessions
DTSTAMP:{dtstamp}
DTSTART:{dtstart}
DTEND:{dtend}
SUMMARY:{title}
DESCRIPTION:{details}
LOCATION:{location}
END:VEVENT
END:VCALENDAR
"""
