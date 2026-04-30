"""
dashboard/app.py — SpectrumGuard Streamlit Dashboard
Main entry point with login session management
Run: streamlit run dashboard/app.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

import streamlit as st

# ── Page config (MUST be first Streamlit call) ─────────────────
st.set_page_config(
    page_title="SpectrumGuard",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS Loader ─────────────────────────────────────────────────
CSS_DIR = ROOT / "assets" / "css"

def load_css():
    css_files = ["theme.css", "typography.css", "style.css", "components.css",
                 "animations.css", "responsive.css"]
    combined = ""
    for fname in css_files:
        fpath = CSS_DIR / fname
        if fpath.exists():
            combined += fpath.read_text(encoding="utf-8") + "\n"
    if combined:
        st.markdown(f"<style>{combined}</style>", unsafe_allow_html=True)

load_css()

# ── Auth ───────────────────────────────────────────────────────
from security.auth import authenticate_user, ensure_admin_exists

ensure_admin_exists()

def login_page():
    st.markdown("""
    <div style='display:flex;align-items:center;justify-content:center;min-height:80vh;'>
    <div style='background:var(--bg-secondary);border:1px solid var(--border-subtle);
                border-top:3px solid var(--accent-cyan);border-radius:var(--radius-lg);
                padding:48px 40px;min-width:360px;max-width:400px;'>
    <div style='text-align:center;margin-bottom:32px;'>
      <div style='font-size:40px;margin-bottom:8px;'>📡</div>
      <h1 style='font-family:var(--font-display);font-size:22px;letter-spacing:0.18em;
                 color:var(--accent-cyan);margin:0;'>SPECTRUMGUARD</h1>
      <p style='color:var(--text-tertiary);font-size:12px;margin-top:4px;'>
        AI-Powered Spectrum Monitoring | ITC-Egypt 2026</p>
    </div>
    """, unsafe_allow_html=True)

    with st.form("login_form"):
        username = st.text_input("Username", placeholder="admin")
        password = st.text_input("Password", type="password", placeholder="••••••••")
        submitted = st.form_submit_button("🔐 Sign In", use_container_width=True)

        if submitted:
            user = authenticate_user(username, password)
            if user:
                st.session_state["authenticated"] = True
                st.session_state["user"] = user
                st.success(f"Welcome, {user['username']}!")
                st.rerun()
            else:
                st.error("❌ Invalid credentials. Default: admin / admin123")

    st.markdown("</div></div>", unsafe_allow_html=True)


# ── Session Check ──────────────────────────────────────────────
if not st.session_state.get("authenticated"):
    login_page()
    st.stop()

# ── Sidebar Navigation ─────────────────────────────────────────
user = st.session_state.get("user", {})

with st.sidebar:
    st.markdown(f"""
    <div style='padding:16px 0 8px;text-align:center;'>
      <div style='font-size:32px;'>📡</div>
      <div style='font-family:var(--font-display);font-size:16px;letter-spacing:0.14em;
                  color:var(--accent-cyan);font-weight:700;'>SPECTRUMGUARD</div>
      <div style='font-size:11px;color:var(--text-tertiary);margin-top:2px;'>ITC-Egypt 2026</div>
    </div>
    <hr style='border-color:var(--border-subtle);margin:8px 0 16px;'/>
    <div style='font-size:12px;color:var(--text-tertiary);padding:0 8px 12px;'>
      👤 {user.get('username','—')} &nbsp;|&nbsp; {user.get('role','—')}
    </div>
    """, unsafe_allow_html=True)

    pages = {
        "🏠 Home": "home",
        "📡 Real-Time Monitor": "realtime",
        "📜 History": "history",
        "📊 Analytics": "analytics",
        "📋 Reports": "reports",
        "🖥️ System Monitor": "system_monitor",
        "🗺️ Live Map": "live_map",
        "🚨 Alerts Log": "alerts_log",
        "🤖 AI Agent Chat": "agent_chat",
    }

    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "home"

    for label, key in pages.items():
        active = st.session_state["current_page"] == key
        btn_style = "background:var(--accent-cyan-trace);color:var(--accent-cyan);border-left:2px solid var(--accent-cyan);" if active else ""
        if st.button(label, key=f"nav_{key}", use_container_width=True):
            st.session_state["current_page"] = key
            st.rerun()

    st.markdown("<hr style='border-color:var(--border-subtle);margin:16px 0;'/>", unsafe_allow_html=True)
    if st.button("🚪 Logout", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

# ── Page Router ────────────────────────────────────────────────
page = st.session_state.get("current_page", "home")

if page == "home":
    from dashboard.pages.home import render
elif page == "realtime":
    from dashboard.pages.realtime import render
elif page == "history":
    from dashboard.pages.history import render
elif page == "analytics":
    from dashboard.pages.analytics import render
elif page == "reports":
    from dashboard.pages.reports import render
elif page == "system_monitor":
    from dashboard.pages.system_monitor import render
elif page == "live_map":
    from dashboard.pages.live_map import render
elif page == "alerts_log":
    from dashboard.pages.alerts_log import render
elif page == "agent_chat":
    from dashboard.pages.agent_chat import render
else:
    from dashboard.pages.home import render

render()
