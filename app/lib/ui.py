import streamlit as st
from .branding import APP_NAME
from .analytics import inject_analytics

_BASE_CSS = """
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Merriweather:wght@400;700&display=swap" rel="stylesheet"/>
<style>
:root {
  --color-primary: #4F46E5;
  --color-secondary: #10B981;
  --color-accent: #F59E0B;
  --bg: #FFFFFF;
  --bg-alt: #F5F7FB;
  --text: #0F172A;
  --muted: #64748B;
  --card: #FFFFFF;
  --border: #E5E7EB;
  --radius: 14px;
  --shadow: 0 1px 2px rgba(16,24,40,.06), 0 2px 8px rgba(16,24,40,.08);
}
[data-theme="dark"] {
  --bg: #0B1220;
  --bg-alt: #0F172A;
  --text: #E5E7EB;
  --card: #111827;
  --border: #1F2937;
}
html, body { background: var(--bg) !important; color: var(--text) !important;
  font-family: Inter, system-ui, -apple-system, Segoe UI, Roboto, "Helvetica Neue", Arial !important; }
h1,h2,h3,h4 { font-family: Inter, sans-serif !important; }
.card { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius);
  padding: 16px 18px; box-shadow: var(--shadow); transition: transform .12s ease, box-shadow .12s ease; }
.card:hover { transform: translateY(-1px); box-shadow: 0 10px 16px rgba(0,0,0,.08); }
.badge { display:inline-block; padding:6px 10px; border-radius:999px; background: var(--bg-alt); border: 1px solid var(--border); color: var(--text); font-size:.85rem }
.skeleton { background: linear-gradient(90deg, rgba(0,0,0,.06) 25%, rgba(0,0,0,.12) 37%, rgba(0,0,0,.06) 63%); background-size: 400% 100%;
  animation: shimmer 1.4s ease infinite; border-radius: 12px; }
@keyframes shimmer { 0% { background-position: -400px 0 } 100% { background-position: 400px 0 } }
a { text-decoration: none; }
</style>
<script>document.documentElement.setAttribute('data-theme', localStorage.getItem('theme')||'light');</script>
"""

def inject_base():
    st.set_page_config(page_title=APP_NAME, page_icon="🧠", layout="wide")
    st.markdown(_BASE_CSS, unsafe_allow_html=True)
    with st.sidebar:
        dark = st.toggle("Dark mode", key="theme_toggle", value=(st.session_state.get("theme","light")=="dark"))
        st.session_state["theme"] = "dark" if dark else "light"
        st.markdown(
            f"<script>localStorage.setItem('theme','{st.session_state['theme']}');"
            f"document.documentElement.setAttribute('data-theme','{st.session_state['theme']}')</script>",
            unsafe_allow_html=True,
        )
    inject_analytics()

def header(title: str, subtitle: str = ""):
    st.markdown(
        f"<div class='card'><h1 style='margin:0'>{title}</h1>"
        f"<p style='margin:6px 0 0;color:var(--muted)'>{subtitle}</p></div>",
        unsafe_allow_html=True,
    )

def card(title: str, body: str, right: str = ""):
    st.markdown(
        f"<div class='card'><div style='display:flex;justify-content:space-between;align-items:center'>"
        f"<div><h3 style='margin:0'>{title}</h3><div style='margin-top:6px;color:var(--muted)'>{body}</div></div>"
        f"<div>{right}</div></div></div>",
        unsafe_allow_html=True,
    )

def badge(text: str):
    st.markdown(f"<span class='badge'>{text}</span>", unsafe_allow_html=True)

def skeleton(height: int = 80):
    st.markdown(f"<div class='skeleton' style='height:{height}px;width:100%'></div>", unsafe_allow_html=True)
