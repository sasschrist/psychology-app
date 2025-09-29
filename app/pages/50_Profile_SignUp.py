import os, re, time
import streamlit as st
from datetime import datetime, timezone
from supabase import create_client
from gotrue.errors import AuthApiError

# Config
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_ANON_KEY")
REDIRECT_URL = os.getenv("SUPABASE_REDIRECT_URL", "http://localhost:8501")
supabase = create_client(SUPABASE_URL, SUPABASE_KEY) if SUPABASE_URL and SUPABASE_KEY else None

# Helpers
def now_iso():
    return datetime.now(timezone.utc).isoformat()

def validate_email(e: str) -> bool:
    return re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", e or "") is not None

# UI
st.set_page_config(page_title="Signup", page_icon="🧠", layout="centered")
st.title("🧠 Account Signup")
st.write("Patients sign up normally. Therapists must also provide the special key.")

email = st.text_input("📧 Email", placeholder="you@example.com")
password = st.text_input("🔑 Password", type="password")
password2 = st.text_input("🔑 Re-enter Password", type="password")
full_name = st.text_input("👤 Full Name")
special_key = st.text_input("🗝️ Therapist Key (leave blank if patient)", type="password")
submit = st.button("🚀 Create account")

if submit:
    if not supabase:
        st.error("⚠️ Supabase not configured. Check env.yaml")
        st.stop()

    email = (email or "").strip().lower()
    if not validate_email(email):
        st.error("⚠️ Invalid email")
        st.stop()

    if password != password2:
        st.error("⚠️ Passwords do not match")
        st.stop()

    role = "patient"
    if special_key.strip():
        if special_key.strip() == "ClarkisSuperman":
            role = "therapist"
        else:
            st.error("❌ Invalid special key for therapist signup")
            st.stop()

    with st.spinner("Creating account…"):
        try:
            time.sleep(1)
            res = supabase.auth.sign_up({
                "email": email,
                "password": password,
                "options": {"email_redirect_to": REDIRECT_URL}
            })
            st.success(f"✅ Signup succeeded for {email}")

            user = getattr(res, "user", None)
            if user:
                supabase.table("profiles").upsert({
                    "id": user.id,
                    "full_name": full_name,
                    "role": role,
                    "created_at": now_iso()
                }).execute()

        except AuthApiError as e:
            st.error(f"Auth error: {e}")
        except Exception as e:
            st.error(f"Signup failed: {e}")
