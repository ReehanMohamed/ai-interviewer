import streamlit as st

from app.models.database import initialize_database
from app.services.auth_service import AuthService

initialize_database()
auth_service = AuthService()

home_page = st.Page(
    "landing_page.py",
    title="Home",
    url_path="home",
    default=True,
)
dashboard_page = st.Page(
    "streamlit_app.py",
    title="Dashboard",
    url_path="dashboard",
)
login_page = st.Page(
    "login_page.py",
    title="Sign in",
    url_path="login",
)
signup_page = st.Page(
    "signup_page.py",
    title="Create account",
    url_path="signup",
)
demo_page = st.Page(
    "demo_page.py",
    title="Try Demo",
    url_path="demo",
)

navigation = st.navigation(
    [home_page, login_page, signup_page, dashboard_page, demo_page],
    position="hidden",
)

auth_token = st.session_state.get("auth_token")
current_user = auth_service.current_user(auth_token)
if auth_token and not current_user:
    st.session_state.pop("auth_token", None)
    st.session_state.pop("auth_user", None)

is_demo = bool(st.session_state.get("demo_mode"))
if navigation.url_path == "dashboard" and not current_user and not is_demo:
    st.switch_page("login_page.py")

navigation.run()
