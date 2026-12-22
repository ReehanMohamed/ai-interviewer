from pathlib import Path
import sqlite3

import streamlit as st

from app.repositories.auth_repository import DuplicateEmailError
from app.services.auth_service import (
    AuthService,
    AuthValidationError,
    LoginRejectedError,
)


auth_service = AuthService()


def _setup_page(title: str) -> None:
    st.set_page_config(
        page_title=f"{title} · AI Interviewer",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    styles = Path(__file__).with_name("auth.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{styles}</style>", unsafe_allow_html=True)
    st.markdown(
        """
        <div class="auth-topbar">
          <a class="auth-brand" href="/">
            <span class="auth-logo"><svg aria-hidden="true" viewBox="0 0 32 32" fill="none">
              <path d="M5.5 7.5A3.5 3.5 0 0 1 9 4h14a3.5 3.5 0 0 1 3.5 3.5v10A3.5 3.5 0 0 1 23 21H14l-6.5 5v-5A3.5 3.5 0 0 1 5.5 17.5v-10Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>
              <path d="m16 8 .9 2.6 2.6.9-2.6.9L16 15l-.9-2.6-2.6-.9 2.6-.9L16 8Z" fill="currentColor"/>
            </svg></span>
            <span>AI Interviewer</span>
          </a>
          <a class="auth-back" href="/">Back to home</a>
        </div>
        <div class="auth-root"></div>
        """,
        unsafe_allow_html=True,
    )


def _render_product_panel() -> None:
    st.markdown(
        """
        <section class="auth-product">
          <div class="auth-product-copy">
            <span class="auth-eyebrow">Practice Smarter. Interview Better.</span>
            <h1>A little practice<br>can change what<br>comes next.</h1>
            <p>Prepare for the conversation ahead with resume-aware practice and feedback you can put to work.</p>
          </div>
          <div class="auth-preview">
            <div class="auth-preview-header"><span class="auth-live"></span> YOUR NEXT SESSION <small>05:00</small></div>
            <div class="auth-preview-question">
              <span>QUESTION 01</span>
              <b>What project best shows how you solve problems?</b>
            </div>
            <div class="auth-preview-progress"><i></i><i></i><i></i><i></i><i></i></div>
            <div class="auth-preview-note"><span>82</span><div><b>Practice with direction</b><small>Feedback grounded in your answers</small></div></div>
          </div>
          <div class="auth-product-foot"><span>Resume-aware practice</span><i></i><span>Private account</span></div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def _render_demo_link() -> None:
    st.markdown(
        '<a class="auth-demo" href="/demo"><span>Try Demo</span><span>Explore the full interview experience without creating an account</span><b>→</b></a>',
        unsafe_allow_html=True,
    )


def render_login() -> None:
    _setup_page("Sign in")
    left, right = st.columns([1.05, 0.95], gap="large")
    with left:
        _render_product_panel()
    with right:
        with st.container(border=True):
            st.markdown('<div class="auth-eyebrow">YOUR NEXT STEP STARTS HERE</div>', unsafe_allow_html=True)
            st.markdown('<div class="auth-title">Welcome back</div>', unsafe_allow_html=True)
            st.markdown('<div class="auth-subtitle">Sign in to continue your interview practice.</div>', unsafe_allow_html=True)
            _render_demo_link()
            st.markdown('<div class="auth-divider"><span>or sign in with your account</span></div>', unsafe_allow_html=True)

            with st.form("login_form", clear_on_submit=False):
                email = st.text_input("Email address", placeholder="you@example.com")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)

            if submitted:
                try:
                    user, token = auth_service.login(email, password)
                    st.session_state["auth_token"] = token
                    st.session_state["auth_user"] = user
                    st.session_state["demo_mode"] = False
                    st.switch_page("streamlit_app.py")
                except LoginRejectedError as exc:
                    st.error(str(exc))
                except sqlite3.Error:
                    st.error("Sign-in is temporarily unavailable. Please try again.")

            st.markdown(
                '<div class="auth-footnote">New to AI Interviewer? <a href="/signup">Create an account</a></div>',
                unsafe_allow_html=True,
            )


def render_signup() -> None:
    _setup_page("Create account")
    left, right = st.columns([1.05, 0.95], gap="large")
    with left:
        _render_product_panel()
    with right:
        with st.container(border=True):
            st.markdown('<div class="auth-eyebrow">A BETTER WAY TO PREPARE</div>', unsafe_allow_html=True)
            st.markdown('<div class="auth-title">Create your account</div>', unsafe_allow_html=True)
            st.markdown('<div class="auth-subtitle">Set up your account to start personalised interview practice.</div>', unsafe_allow_html=True)
            _render_demo_link()
            st.markdown('<div class="auth-divider"><span>or create an account</span></div>', unsafe_allow_html=True)

            with st.form("signup_form", clear_on_submit=False):
                display_name = st.text_input("Full name", placeholder="Alex Morgan")
                email = st.text_input("Email address", placeholder="you@example.com")
                password = st.text_input("Password", type="password", placeholder="At least 10 characters")
                confirm_password = st.text_input("Confirm password", type="password", placeholder="Enter it again")
                st.caption("Use 10–128 characters. Your password is stored as a salted PBKDF2 hash.")
                submitted = st.form_submit_button("Create account", type="primary", use_container_width=True)

            if submitted:
                if password != confirm_password:
                    st.error("The passwords do not match.")
                else:
                    try:
                        user, token = auth_service.create_account(display_name, email, password)
                        st.session_state["auth_token"] = token
                        st.session_state["auth_user"] = user
                        st.session_state["demo_mode"] = False
                        st.switch_page("streamlit_app.py")
                    except (AuthValidationError, DuplicateEmailError) as exc:
                        st.error(str(exc))
                    except sqlite3.Error:
                        st.error("Account creation is temporarily unavailable. Please try again.")

            st.markdown(
                '<div class="auth-footnote">Already have an account? <a href="/login">Sign in</a></div>',
                unsafe_allow_html=True,
            )
