import re
import streamlit as st
from lib.db import get_supabase

# -----------------------------------------------
# Utilities
# -----------------------------------------------
def _is_email(s: str) -> bool:
    """Basic email regex check (not full RFC)."""
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", s or ""))

# -----------------------------------------------
# Signup UI
# -----------------------------------------------
def signup_ui():
    st.subheader("📝 Patient Signup")
    email = st.text_input("📧 Email")
    pwd = st.text_input("🔑 Password", type="password")

    if st.button("🚀 Create Account", type="primary", use_container_width=True):
        if not _is_email(email):
            st.error("⚠️ Enter a valid email address.")
            st.stop()

        sb = get_supabase()
        try:
            res = sb.auth.sign_up({"email": email, "password": pwd})
            st.success("✅ Account created. Please check your email to confirm your signup.")
        except Exception as e:
            st.error(f"❌ Signup failed: {e}")

# -----------------------------------------------
# Login UI
# -----------------------------------------------
def login_ui():
    st.subheader("🔑 Sign in")
    email = st.text_input("📧 Email")
    pwd = st.text_input("🔑 Password (leave blank for magic link)", type="password")

    if st.button("➡️ Continue", type="primary", use_container_width=True):
        if not _is_email(email):
            st.error("⚠️ Enter a valid email address.")
            st.stop()

        sb = get_supabase()
        try:
            if pwd:
                res = sb.auth.sign_in_with_password({"email": email, "password": pwd})
            else:
                res = sb.auth.sign_in_with_otp({"email": email})
                st.success("📩 Check your email for the confirmation link.")
                st.stop()

            if res and getattr(res, "user", None):
                st.session_state["user"] = {
                    "id": res.user.id,
                    "email": res.user.email,
                }
                st.rerun()
            else:
                st.error("❌ Login failed. No user returned.")
        except Exception as e:
            st.error(f"❌ Login failed: {e}")

# -----------------------------------------------
# Require login decorator/helper
# -----------------------------------------------
def require_login():
    """Block page access if user not logged in."""
    if "user" not in st.session_state:
        st.error("🔒 You must log in to view this page.")
        st.stop()

# -----------------------------------------------
# Get current user's profile from Supabase
# -----------------------------------------------
def get_profile():
    """Fetch the current user's profile from Supabase."""
    if "user" not in st.session_state:
        return None

    user = st.session_state["user"]
    sb = get_supabase()

    try:
        res = (
            sb.table("profiles")
            .select("*")
            .eq("id", user["id"])
            .maybe_single()
            .execute()
        )
        if res.data:
            return res.data
    except Exception as e:
        st.error(f"❌ Failed to fetch profile: {e}")
    return None
