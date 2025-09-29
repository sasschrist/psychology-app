import streamlit as st
import datetime as dt
from lib.ui import inject_base, header
from lib.auth import require_login
from lib.roles import get_role
from lib.db import get_supabase

inject_base()
require_login()
role = get_role()
header("Transcripts", "Search, preview, and download securely.")

with st.container():
    kcol, tcol, rcol = st.columns([2, 1, 1])
    with kcol:
        kw = st.text_input("Search keywords")
    with tcol:
        therapist = st.text_input("Therapist (name)")
    with rcol:
        rng = st.date_input(
            "Date range",
            value=[dt.date.today() - dt.timedelta(days=30), dt.date.today()],
        )
    start = rng[0] if isinstance(rng, list) and len(rng) == 2 else None
    end = rng[1] if isinstance(rng, list) and len(rng) == 2 else None

sb = get_supabase()
if role == "therapist":
    q = sb.table("transcripts").select("*")
else:
    user = sb.auth.get_user()
    if not user or not user.user:
        st.stop()
    uid = user.user.id
    q = sb.table("transcripts").select("*").eq("user_id", uid)

if kw: q = q.ilike("summary", f"%{kw}%")
if therapist: q = q.ilike("therapist", f"%{therapist}%")
if start: q = q.gte("created_at", str(start))
if end: q = q.lte("created_at", str(end))

try:
    results = q.order("created_at", desc=True).limit(20).execute().data or []
except Exception as e:
    st.error(f"Query failed: {e}")
    results = []

if not results:
    st.info("No transcripts yet.")
else:
    for t in results:
        with st.container(border=True):
            st.write(
                f"{t.get('title','Session')} · {t.get('created_at','')[:16]} · "
                f"{t.get('therapist','—')} – {t.get('patient','—')}"
            )
            st.write(t.get('summary', '(no summary)'))
            url = t.get("file_url", "")
            if url:
                st.markdown(f"<a href='{url}' target='_blank'>Download transcript</a>", unsafe_allow_html=True)
