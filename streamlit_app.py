import asyncio
import time
from html import escape
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from app.core.config import UPLOAD_DIR
from app.models.database import initialize_database
from app.repositories.session_repository import SessionRepository
from app.services.auth_service import AuthService
from app.services.avatar_service import AvatarService, AvatarUnavailableError
from app.services.evaluation_service import EvaluationService
from app.services.interview_service import InterviewService
from app.services.llm_service import LLMService
from app.services.resume_service import ResumeService, ResumeValidationError


st.set_page_config(
    page_title="InterviewLab — AI Interview Coach",
    layout="wide",
    initial_sidebar_state="collapsed",
)

initialize_database()
repository = SessionRepository()
resume_service = ResumeService()
dashboard_styles = Path(__file__).with_name("dashboard.css").read_text(encoding="utf-8")
st.markdown(f"<style>{dashboard_styles}</style>", unsafe_allow_html=True)

if "screen" not in st.session_state:
    st.session_state.screen = "home"
if "turns" not in st.session_state:
    st.session_state.turns = []

JAMES_AVATAR = Path(__file__).with_name("assets") / "james-avatar.svg"
TYPING_MIN_SECONDS = 1.5


def run_async(awaitable):
    return asyncio.run(awaitable)


def render_dashboard_topbar():
    account = st.session_state.get("auth_user") or {}
    is_demo = bool(st.session_state.get("demo_mode"))
    with st.container(key="dashboard-topbar"):
        brand, account_info, account_action = st.columns([2.5, 2, 1])
        with brand:
            st.markdown(
                """
                <div class="dashboard-brand">
                  <span class="dashboard-brand-mark">
                    <svg aria-hidden="true" viewBox="0 0 32 32" fill="none">
                      <path d="M5.5 7.5A3.5 3.5 0 0 1 9 4h14a3.5 3.5 0 0 1 3.5 3.5v10A3.5 3.5 0 0 1 23 21H14l-6.5 5v-5A3.5 3.5 0 0 1 5.5 17.5v-10Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>
                      <path d="m16 8 .9 2.6 2.6.9-2.6.9L16 15l-.9-2.6-2.6-.9 2.6-.9L16 8Z" fill="currentColor"/>
                    </svg>
                  </span>
                  <span>AI Interviewer</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with account_info:
            if is_demo:
                status = "Exploring with demo access"
            else:
                email = escape(str(account.get("email") or "Your account"))
                status = f"Signed in as <strong>{email}</strong>"
            st.markdown(
                f'<div class="dashboard-account"><span class="account-status-dot"></span>{status}</div>',
                unsafe_allow_html=True,
            )
        with account_action:
            action_label = "Exit demo" if is_demo else "Sign out"
            if st.button(action_label, key="dashboard_account_action", use_container_width=True):
                AuthService().logout(st.session_state.get("auth_token"))
                st.session_state.pop("auth_token", None)
                st.session_state.pop("auth_user", None)
                st.session_state.pop("demo_mode", None)
                st.switch_page("landing_page.py")


def render_typing_indicator():
    placeholder = st.empty()
    with placeholder.container():
        with st.chat_message("assistant", avatar=str(JAMES_AVATAR)):
            st.markdown(
                '<div class="message-author">James <span>AI interviewer</span></div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                '<div class="typing-copy" aria-label="James is typing">'
                'James is typing<span class="typing-dots" aria-hidden="true"><i></i><i></i><i></i></span>'
                "</div>",
                unsafe_allow_html=True,
            )
    return placeholder


def finish_typing_indicator(placeholder, started_at):
    remaining = TYPING_MIN_SECONDS - (time.monotonic() - started_at)
    if remaining > 0:
        time.sleep(remaining)
    placeholder.empty()


def clear_interview():
    for key in ("interview_id", "turns", "current_question_id", "report"):
        st.session_state.pop(key, None)


def show_home():
    left, right = st.columns([1.25, 0.75], gap="large")
    with left:
        st.markdown('<div class="hero"><div class="eyebrow">Practice with purpose</div>', unsafe_allow_html=True)
        st.markdown("# Walk into every interview prepared.")
        st.markdown(
            '<p class="muted" style="font-size:18px">Upload your resume and rehearse a role-specific conversation. '
            'Get clear, evidence-based feedback you can act on.</p>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="notice">Practice coaching scores are estimates, not hiring decisions.</div>',
            unsafe_allow_html=True,
        )
        st.write("")
        if st.button("Start interview", type="primary", key="start_landing"):
            st.session_state.screen = "candidate"
            st.rerun()
    with right:
        st.markdown("### A more prepared you")
        st.markdown(
            """
            <div style="background:white;border:1px solid #dfe7e2;border-radius:18px;padding:24px;margin-top:24px">
            <div class="eyebrow">James · AI interviewer · Question 3 of 5</div>
              <p style="font-size:19px;line-height:1.5;margin-top:28px">
                Tell me about a project where you solved a difficult technical problem.
              </p>
              <div style="height:8px;background:#edf1ee;border-radius:9px;margin:26px 0 12px"></div>
              <div style="height:8px;background:#edf1ee;border-radius:9px;width:75%;margin-bottom:12px"></div>
              <div style="height:8px;background:#edf1ee;border-radius:9px;width:45%"></div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def show_candidate():
    st.markdown('<div class="step">Step 1 of 3 · Candidate details</div>', unsafe_allow_html=True)
    st.title("Tell us who you are")
    st.markdown('<p class="muted">We’ll tailor the interview to your target role.</p>', unsafe_allow_html=True)
    with st.form("candidate_form"):
        name = st.text_input("Full name", value=st.session_state.get("name", ""), placeholder="Alex Morgan")
        role = st.text_input(
            "Target job role",
            value=st.session_state.get("target_role", ""),
            placeholder="Junior Python Developer",
        )
        submitted = st.form_submit_button("Continue", type="primary")
    if submitted:
        if not name.strip() or len(role.strip()) < 2:
            st.error("Enter your name and a target role to continue.")
            return
        candidate = repository.create_candidate(name.strip(), role.strip())
        st.session_state.name = name.strip()
        st.session_state.target_role = role.strip()
        st.session_state.candidate_id = candidate["id"]
        st.session_state.screen = "resume"
        st.rerun()


def show_resume():
    st.markdown('<div class="step">Step 2 of 3 · Resume upload</div>', unsafe_allow_html=True)
    st.title("Add your resume")
    st.markdown('<p class="muted">PDF only · 5 MB maximum · selectable text required</p>', unsafe_allow_html=True)
    uploaded = st.file_uploader("Choose a PDF resume", type=["pdf"], accept_multiple_files=False)
    if uploaded is not None and st.button("Upload and analyse resume", type="primary", key="process_resume"):
        with st.spinner("Validating and analysing your resume…"):
            try:
                storage_key, text = resume_service.validate_and_extract(
                    uploaded.name,
                    uploaded.type or "",
                    uploaded.getvalue(),
                )
                resume = repository.create_resume(
                    st.session_state.candidate_id,
                    uploaded.name,
                    storage_key,
                    text,
                )
                profile = run_async(LLMService().analyze_resume(text))
                repository.update_resume_profile(resume["id"], profile.model_dump())
                st.session_state.resume_id = resume["id"]
                st.session_state.profile = profile.model_dump()
                st.success("Resume analysed successfully.")
            except ResumeValidationError as exc:
                st.error(str(exc))
            except Exception:
                st.error("Resume analysis failed. Please retry; no interview was started.")

    profile = st.session_state.get("profile")
    if profile:
        st.subheader("Extracted profile")
        skills = profile.get("skills", [])
        if skills:
            st.write("**Skills and technologies**")
            st.markdown("  ".join(f"`{skill}`" for skill in skills))
        with st.expander("Review all extracted sections"):
            for label, key in (
                ("Education", "education"),
                ("Work experience", "work_experience"),
                ("Projects", "projects"),
                ("Certifications", "certifications"),
                ("Achievements", "achievements"),
                ("Potential interview topics", "potential_topics"),
            ):
                values = profile.get(key, [])
                if values:
                    st.markdown(f"**{label}**")
                    for value in values:
                        st.write(f"- {value}")
        if st.button("Continue to interview setup", type="primary"):
            st.session_state.screen = "setup"
            st.rerun()
    col1, _ = st.columns([1, 4])
    with col1:
        if st.button("← Back"):
            st.session_state.screen = "candidate"
            st.rerun()


def show_setup():
    st.markdown('<div class="step">Step 3 of 3 · Interview setup</div>', unsafe_allow_html=True)
    st.title("Choose your interview mode")
    st.markdown('<p class="muted">Questions will reflect your resume and target role.</p>', unsafe_allow_html=True)
    mode = st.radio(
        "Interview mode",
        ["Text interview", "Video interview"],
        horizontal=True,
        help="Video mode requires a confirmed Beyond Presence integration. Text mode is always available.",
    )
    difficulty = st.selectbox("Difficulty", ["Beginner", "Intermediate", "Advanced"], index=1)
    count = st.select_slider("Question count", options=[5, 8, 10], value=5)
    video_ready = True
    if mode == "Video interview":
        try:
            AvatarService().create_session("setup-preview", "")
        except AvatarUnavailableError as exc:
            video_ready = False
            st.warning(
                f"{exc} Then restart the app and select Video interview again."
            )
        else:
            st.success(
                "Your Beyond Presence agent is configured. The interview room will open below when the interview starts."
            )
    start, back = st.columns([1, 5])
    with start:
        if st.button("Start interview", type="primary", disabled=not video_ready):
            interview = repository.create_interview(
                st.session_state.candidate_id,
                st.session_state.resume_id,
                "VIDEO" if mode == "Video interview" else "TEXT",
                difficulty,
                count,
            )
            st.session_state.interview_id = interview["id"]
            st.session_state.mode = interview["mode"]
            st.session_state.question_limit = count
            st.session_state.screen = "interview"
            st.rerun()
    with back:
        if st.button("← Back to resume"):
            st.session_state.screen = "resume"
            st.rerun()


def ensure_first_question():
    interview_id = st.session_state.interview_id
    interview = repository.get_interview(interview_id)
    turns = repository.get_turns(interview_id)
    if interview["status"] == "CREATED" and not turns:
        typing_indicator = render_typing_indicator()
        typing_started = time.monotonic()
        try:
            run_async(InterviewService().start(interview_id))
            finish_typing_indicator(typing_indicator, typing_started)
        except Exception:
            typing_indicator.empty()
            raise
        st.rerun()
    st.session_state.turns = repository.get_turns(interview_id)


def show_interview():
    ensure_first_question()
    interview = repository.get_interview(st.session_state.interview_id)
    turns = repository.get_turns(st.session_state.interview_id)
    questions = [turn for turn in turns if turn["speaker"] == "AI"]
    question_index = min(len(questions), interview["question_limit"])
    st.markdown(
        f'<div class="step">{"Video" if interview["mode"] == "VIDEO" else "Text"} interview · '
        f'Question {question_index} of {interview["question_limit"]}</div>',
        unsafe_allow_html=True,
    )
    st.title(f"Practice interview for {st.session_state.target_role}")
    st.progress(min(question_index / interview["question_limit"], 1.0))
    if interview["mode"] == "VIDEO":
        latest_question = next(
            (turn for turn in reversed(turns) if turn["speaker"] == "AI"),
            None,
        )
        try:
            avatar_session = AvatarService().create_session(
                interview["id"],
                latest_question["content"] if latest_question else "",
            )
        except AvatarUnavailableError as exc:
            st.error(str(exc))
        else:
            question_text = escape(
                latest_question["content"] if latest_question else "Your interview is ready."
            )
            st.markdown(
                f'<div class="video-room-question"><span>QUESTION FOR JAMES</span><p>{question_text}</p></div>',
                unsafe_allow_html=True,
            )
            components.iframe(
                avatar_session["room_url"],
                height=600,
                scrolling=False,
            )
            st.caption(
                "Speak your answer in the video room, then enter it below to include it in this app's transcript and scorecard."
            )

    for turn in turns:
        is_interviewer = turn["speaker"] == "AI"
        avatar = str(JAMES_AVATAR) if is_interviewer else ":material/person:"
        with st.chat_message("assistant" if is_interviewer else "user", avatar=avatar):
            if is_interviewer:
                author = '<div class="message-author">James <span>AI interviewer</span></div>'
            else:
                candidate_name = escape(str(st.session_state.get("name") or "You"))
                author = f'<div class="message-author">{candidate_name} <span>Your answer</span></div>'
            st.markdown(author, unsafe_allow_html=True)
            st.markdown(turn["content"])

    latest_question = next((turn for turn in reversed(turns) if turn["speaker"] == "AI"), None)
    if latest_question and interview["status"] == "IN_PROGRESS":
        question_id = latest_question["question_id"]
        with st.form("answer_form", clear_on_submit=True):
            answer = st.text_area("Your answer", height=130, max_chars=10000, placeholder="Write your answer here…")
            submitted = st.form_submit_button("Send answer", type="primary", disabled=not answer.strip())
        if submitted:
            typing_indicator = None
            try:
                if interview["current_question_index"] < interview["question_limit"]:
                    typing_indicator = render_typing_indicator()
                    typing_started = time.monotonic()
                result = run_async(
                    InterviewService().answer(st.session_state.interview_id, question_id, answer.strip())
                )
                if typing_indicator:
                    finish_typing_indicator(typing_indicator, typing_started)
                if result.get("completed"):
                    report = run_async(EvaluationService().evaluate(st.session_state.interview_id))
                    st.session_state.report = report
                    st.session_state.screen = "report"
                st.rerun()
            except Exception:
                if typing_indicator:
                    typing_indicator.empty()
                st.error("Your answer could not be submitted. It remains safe to retry.")

    end, _ = st.columns([1, 5])
    with end:
        if st.button("End interview"):
            try:
                with st.spinner("Preparing your evidence-based report…"):
                    run_async(InterviewService().end(st.session_state.interview_id))
                    report = run_async(EvaluationService().evaluate(st.session_state.interview_id))
                st.session_state.report = report
                st.session_state.screen = "report"
                st.rerun()
            except Exception:
                st.error("Evaluation failed. Your transcript is preserved; retry the report.")
                if st.button("Retry evaluation", key="retry_evaluation"):
                    st.session_state.report = run_async(
                        EvaluationService().evaluate(st.session_state.interview_id, retry=True)
                    )
                    st.session_state.screen = "report"
                    st.rerun()


def show_report():
    report = st.session_state.get("report")
    if not report:
        report_row = repository.get_report(st.session_state.interview_id)
        if report_row:
            report = EvaluationService().format_report(report_row)
            st.session_state.report = report
    if not report:
        st.error("The report is not available yet.")
        if st.button("Retry evaluation"):
            try:
                st.session_state.report = run_async(
                    EvaluationService().evaluate(st.session_state.interview_id, retry=True)
                )
                st.rerun()
            except Exception as exc:
                st.error(f"Evaluation could not be generated: {exc}")
        return

    st.markdown(
        f'<div class="step">Interview complete{" · Partial report" if report["is_partial"] else ""}</div>',
        unsafe_allow_html=True,
    )
    st.title("Your performance report")
    left, right = st.columns([1, 2.4], gap="large")
    with left:
        st.metric("Overall coaching score", f'{report["overall_score"]} / 100')
        st.caption("An estimate for practice, not a hiring prediction.")
    with right:
        st.markdown('<div class="report-summary">', unsafe_allow_html=True)
        st.markdown("**Summary**")
        st.write(report["summary"])
        st.markdown("</div>", unsafe_allow_html=True)

    st.subheader("Rubric breakdown")
    for category in report["categories"]:
        col1, col2 = st.columns([1, 3])
        with col1:
            st.write(f'**{category["name"]}** · {category["weight"]}%')
            st.write(f'{category["score"]}/100')
        with col2:
            st.progress(category["score"] / 100)
            st.caption(category["feedback"])

    strengths, improvements = st.columns(2)
    with strengths:
        st.subheader("Strengths")
        for item in report["strengths"]:
            st.write(f"✓ {item}")
    with improvements:
        st.subheader("Improve next")
        for item in report["improvements"]:
            st.write(f"→ {item}")
    st.subheader("Recommended topics")
    st.write(" · ".join(report["recommended_topics"]))
    if report["question_feedback"]:
        st.subheader("Answer feedback")
        for item in report["question_feedback"]:
            with st.expander(item["question"]):
                st.markdown(f'**Your answer:** {item["answer"]}')
                st.markdown(f'**Feedback:** {item["feedback"]}')
                st.markdown(f'**Try structuring it as:** {item["improved_answer_outline"]}')

    retake, delete = st.columns([1, 4])
    with retake:
        if st.button("Retake interview", type="primary"):
            clear_interview()
            st.session_state.screen = "setup"
            st.rerun()
    with delete:
        if st.button("Delete session and resume"):
            interview = repository.get_interview(st.session_state.interview_id)
            resume = repository.get_resume(interview["resume_id"]) if interview and interview["resume_id"] else None
            if resume and resume.get("storage_key"):
                (UPLOAD_DIR / resume["storage_key"]).unlink(missing_ok=True)
            repository.delete_interview(st.session_state.interview_id)
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.success("Session and associated resume data were deleted.")
            st.rerun()


screens = {
    "home": show_home,
    "candidate": show_candidate,
    "resume": show_resume,
    "setup": show_setup,
    "interview": show_interview,
    "report": show_report,
}
render_dashboard_topbar()
screens.get(st.session_state.screen, show_home)()
