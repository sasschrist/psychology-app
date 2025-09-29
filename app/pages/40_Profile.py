import streamlit as st
from lib.ui import inject_base, header
from lib.auth import require_login
from lib.db import get_supabase
from datetime import datetime

inject_base()
require_login()
header("Profile", "Manage your information.")

sb = get_supabase()
user = sb.auth.get_user()
if not user or not user.user:
    st.stop()
uid = user.user.id

# Try to fetch profile safely
try:
    resp = sb.table("profiles").select("*").eq("id", uid).maybe_single().execute()
    prof = resp.data if resp and hasattr(resp, "data") else {}
except Exception as e:
    st.warning(f"?? Profile fetch issue: {e}")

# Provide safe defaults if columns missing
full_name = st.text_input("Full name", value=prof.get("full_name", ""))
avatar = st.text_input("Avatar URL", value=prof.get("avatar_url", ""))
phone = st.text_input("Mobile (for reminders)", value=prof.get("phone", ""))
role = st.text_input("Role", value=prof.get("role", "patient"))

if st.button("Save", type="primary"):
    try:
        sb.table("profiles").upsert({
            "id": uid,
            "full_name": full_name,
            "avatar_url": avatar,
            "phone": phone,
            "role": role,
            "updated_at": datetime.utcnow().isoformat()
        }).execute()
        st.success("? Profile updated")
    except Exception as e:
        st.error(f"? Could not save profile: {e}")
