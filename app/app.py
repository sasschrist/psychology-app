import os
import datetime as dt
import streamlit as st
from pathlib import Path

from lib.ui import inject_base, header, card, badge
from lib.auth import login_ui
from lib.roles import get_role
from lib.transcripts import list_recent
from lib.db import get_supabase
from lib.telemetry import init_sentry
from lib.logging_setup import setup_logging  # noqa: F401

init_sentry()
from lib.migrations import ensure_profiles_status_column
ensure_profiles_status_column()
inject_base()

if "user" not in st.session_state:
    login_ui()
    st.page_link("pages/50_Profile_SignUp.py", label="📝 Create a new account")
    st.stop()

role = get_role()
user = st.session_state.get("user", {})

header("Dashboard", "Command center for sessions, transcripts, and billing.")

cols = st.columns(3)
with cols[0]:
    sb = get_supabase()
    try:
        uid = sb.auth.get_user().user.id
        next_sess = (
            sb.table("sessions")
            .select("id,title,start_at,duration_mins,room")
            .eq("user_id", uid)
            .gte("start_at", dt.datetime.utcnow().isoformat())
            .order("start_at", desc=False)
            .limit(1)
            .execute()
            .data
        ) or []
    except Exception:
        next_sess = []
    if next_sess:
        s = next_sess[0]
        body = f"{s.get('title','Session')} - {s.get('start_at','')[:16]} ({s.get('duration_mins',50)} min)"
        card("Next session", body, "")
    else:
        card("Next session", "- Schedule one below", "")

with cols[1]:
    rec = list_recent(3)
    if rec:
        items = "<ul style='margin:0;padding-left:18px'>" + "".join(
            [f"<li>{t['title']} - {t['created_at'][:10]}</li>" for t in rec]
        ) + "</ul>"
        card("Recent transcripts", items, " ")
    else:
        card("Recent transcripts", "- None yet", " ")

with cols[2]:
    card("Reminders", "SMS and email reminders are on.", " ")

st.divider()
st.subheader("Quick Actions")
q1, q2, q3, q4 = st.columns(4)

if role == "therapist":
    with q1: st.page_link("pages/10_Sessions.py", label="📅 Manage Sessions")
    with q2: st.page_link("pages/30_Video_Room.py", label="🎥 Video")
    with q3: st.page_link("pages/20_Transcripts.py", label="📄 Transcripts")
    with q4: st.page_link("pages/80_Admin.py", label="⚙️ Admin")
else:
    with q1: st.page_link("pages/10_Sessions.py", label="📅 Schedule Session")
    with q2: st.page_link("pages/30_Video_Room.py", label="🎥 Join Video")
    with q3: st.page_link("pages/20_Transcripts.py", label="📄 My Transcripts")
    with q4: st.page_link("pages/70_Billing.py", label="💳 Billing")

st.sidebar.title("Navigation")
st.sidebar.write(f"Signed in as {user.get('email','Unknown')}")
if role:
    badge(role.capitalize())
