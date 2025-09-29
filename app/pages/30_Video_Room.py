import streamlit as st

from lib.ui import inject_base, header
from lib.auth import require_login
from lib.video import fetch_twilio_token

# -----------------------------------------------
# Page setup
# -----------------------------------------------
inject_base()
require_login()
header("Video Room", "Pre-join checks and one-click entry.")

# -----------------------------------------------
# Pre-join identity and controls
# -----------------------------------------------
identity = st.session_state.get("user", {}).get("email", "guest")

room = st.text_input("Room Name", value="demo-room").strip()
mute = st.checkbox("Mute microphone before joining", value=False, key="prejoin_mute")
video_off = st.checkbox("Turn off video before joining", value=False, key="prejoin_videooff")

# -----------------------------------------------
# Join button with error handling
# -----------------------------------------------
if st.button("Join room", type="primary", use_container_width=True):
    if not room:
        st.error("⚠️ Please enter a room name before joining.")
    else:
        with st.spinner("🔗 Connecting to video room..."):
            try:
                tok = fetch_twilio_token(room, identity)
                if tok:
                    st.success(f"✅ Connected as **{identity}**")
                    # Open Twilio Prebuilt served by your backend
                    st.markdown(
                        f"[👉 Open Video Room in new tab](https://psychology-backend-929444232348.us-central1.run.app/custom-video?token={tok})",
                        unsafe_allow_html=True
                    )
                else:
                    st.error("❌ Unable to obtain token. Please try again later.")
            except Exception as e:
                st.error(f"🚨 An unexpected error occurred: {e}")

