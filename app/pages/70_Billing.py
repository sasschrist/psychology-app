import os
import requests
import streamlit as st

from lib.ui import inject_base, header
from lib.auth import require_login

inject_base()
require_login()
header("Billing", "Manage your subscription and payments securely.")

api = os.getenv("API_BASE", "").rstrip("/")
if st.button("Open Customer Portal", type="primary"):
    try:
        resp = requests.post(f"{api}/create-portal", json={"customer_id": st.session_state["user"]["id"]}, timeout=20)
        resp.raise_for_status()
        portal_url = (resp.json() or {}).get("url", "")
        if portal_url:
            st.markdown(f"<a href='{portal_url}' target='_blank'>Open Billing Portal</a>", unsafe_allow_html=True)
        else:
            st.error("Portal URL missing in response.")
    except Exception as e:
        st.error(f"Could not create billing portal: {e}")
