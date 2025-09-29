import streamlit as st
from lib.auth import get_profile

def get_role(default: str = None) -> str | None:
    """Return the current user's role, or default if missing."""
    profile = get_profile()
    if not profile:
        return default
    return (profile.get("role") or default or "").lower()

def require_role(allowed: list[str]):
    """Stop page load unless user role is in allowed list."""
    role = get_role()
    if role not in [r.lower() for r in allowed]:
        st.error("🚫 You do not have permission to view this page.")
        st.stop()
