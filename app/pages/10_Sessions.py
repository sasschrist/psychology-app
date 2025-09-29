import streamlit as st
import datetime as dt
from lib.ui import inject_base, header
from lib.auth import require_login
from lib.db import get_supabase
from lib.roles import get_role

inject_base()
require_login()
role = get_role()

if role == "therapist":
    header("👩‍⚕️ Therapist Sessions", "Manage and view all patient appointments.")
    sb = get_supabase()
    sessions = sb.table("sessions").select(
        "id,title,start_at,duration_mins,notes,user_id,room"
    ).order("start_at").execute().data or []
    if not sessions:
        st.info("No sessions scheduled yet.")
    else:
        for s in sessions:
            with st.container(border=True):
                st.write(
                    f"📅 {s.get('title','Session')} – {s.get('start_at','')[:16]} · {s.get('duration_mins',50)} min"
                )
                st.write(f"Patient ID: {s.get('user_id','—')}")
                if s.get("notes"):
                    st.caption(f"📝 Notes: {s['notes']}")
                st.markdown(f"🔗 Room: `{s.get('room','')}`")

else:
    header("🧑 Patient Sessions", "Book and manage your own appointments.")
    col1, col2 = st.columns([2, 1])
    with col1:
        title = st.text_input("Title", value="Therapy Session")
        date = st.date_input("Date", value=dt.date.today())
        time = st.time_input("Start time", value=dt.time(hour=9, minute=0))
        duration = st.number_input(
            "Duration (minutes)", min_value=15, max_value=180, value=50, step=5
        )
        notes = st.text_area("Notes (optional)", placeholder="Goals for this session...")

        start = dt.datetime.combine(date, time)

        create = st.button("Create session", type="primary")
        if create:
            sb = get_supabase()
            u = sb.auth.get_user().user
            data = {
                "user_id": u.id,
                "title": title,
                "start_at": start.isoformat(),
                "duration_mins": int(duration),
                "notes": notes,
                "room": f"room-{u.id[-6:]}-{int(start.timestamp())}",
            }
            try:
                sb.table("sessions").insert(data).execute()
                st.toast("Session scheduled ✔")
            except Exception as e:
                st.error(f"Could not schedule: {e}")

    with col2:
        st.info("📅 Your upcoming sessions will appear here once booked.")
