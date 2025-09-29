import os
import streamlit as st

def inject_analytics() -> None:
    provider = os.getenv("ANALYTICS_PROVIDER", "").lower()
    posthog_key = os.getenv("POSTHOG_KEY", "")
    plausible_domain = os.getenv("PLAUSIBLE_DOMAIN", "")

    if provider == "posthog" and posthog_key:
        st.components.v1.html(
            f"""
<script src="https://cdn.posthog.com/posthog.js"></script>
<script>
  window.posthog = window.posthog || [];
  posthog.init("{posthog_key}", {{ api_host: "https://app.posthog.com" }});
</script>
""",
            height=0,
        )
    elif provider == "plausible" and plausible_domain:
        st.components.v1.html(
            f"""<script defer data-domain="{plausible_domain}" src="https://plausible.io/js/script.js"></script>""",
            height=0,
        )
