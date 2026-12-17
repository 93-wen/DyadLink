import streamlit as st

from modules.auth import render_auth_controls, sync_auth_token
from modules.browser_history import persist_token
from modules.consent import render_consent_controls, render_required_consent
from modules.i18n import render_language_selector, restore_language_preference, tr
from modules.ondevice_asr import ensure_bundle_async
from modules.ui import render_accessibility, render_global_styles


st.set_page_config(
    page_title="DyadLink",
    page_icon="static/favicon.png",
    layout="wide",
    initial_sidebar_state="auto",
)
render_global_styles()
ensure_bundle_async()
persist_token()
sync_auth_token()
restore_language_preference()
render_required_consent()
render_language_selector()
render_consent_controls()
render_accessibility()
render_auth_controls()

navigation = st.navigation(
    [
        st.Page(
            "modules/home.py",
            title=tr("nav_home"),
            icon=":material/chat:",
            default=True,
        ),
        st.Page(
            "modules/history.py",
            title=tr("nav_history"),
            icon=":material/history:",
        ),
        st.Page(
            "modules/dashboard.py",
            title=tr("nav_dashboard"),
            icon=":material/insights:",
        ),
    ],
    position="sidebar",
)
navigation.run()
