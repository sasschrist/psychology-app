import os
import requests
import streamlit as st

from lib.ui import inject_base, header
from lib.auth import require_login
from lib.roles import require_role
from lib.db import get_supabase

inject_base()
require_login()
require_role(["admin"])
header("Admin", "Manage users, health and roles.")

col1, col2 = st.columns(2)
with col1:
    try:
        api = os.getenv("EXTERNAL_URL", "http://localhost:8000").rstrip("/")
        h = requests.get(f"{api}/health", timeout=10).text
        st.metric("Backend health", h)
    except Exception as e:
        st.error(str(e))
with col2:
    st.metric("Active Patients", "—")

st.divider()
st.subheader("User Management")

sb = get_supabase()
pending = (
    sb.table("profiles")
    .select("*")
    .eq("role", "therapist")
    .eq("status", "pending")
    .execute()
    .data
    or []
)

if not pending:
    st.info("No pending therapist signups.")
else:
    for t in pending:
        with st.container(border=True):
            st.write(f"📧 {t.get('email')} — {t.get('full_name','')}")
            c1, c2 = st.columns(2)
            with c1:
                if st.button(f"Approve {t['id']}", key=f"approve-{t['id']}"):
                    sb.table("profiles").update({"status": "active"}).eq("id", t["id"]).execute()
                    st.success("Therapist approved ✔")
            with c2:
                if st.button(f"Reject {t['id']}", key=f"reject-{t['id']}"):
                    sb.table("profiles").update({"status": "rejected"}).eq("id", t["id"]).execute()
                    st.error("Therapist rejected ✖")
