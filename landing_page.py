from pathlib import Path

import streamlit as st


st.set_page_config(
    page_title="AI Interviewer — Practice Smarter. Interview Better.",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def icon(name: str, size: int = 20) -> str:
    paths = {
        "spark": '<path d="m12 3 1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8L12 3Z"/><path d="m19 14 .9 2.1L22 17l-2.1.9L19 20l-.9-2.1L16 17l2.1-.9L19 14Z"/>',
        "user": '<circle cx="12" cy="8" r="3.5"/><path d="M5 20a7 7 0 0 1 14 0"/>',
        "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/><path d="M14 2v6h6M8 13h8M8 17h8"/>',
        "chat": '<path d="M20 11.5a7.5 7.5 0 0 1-7.5 7.5H6l-3 2v-6a7.5 7.5 0 1 1 17-3.5Z"/><path d="M8 11h.01M12 11h.01M16 11h.01"/>',
        "chart": '<path d="M4 19V5M4 19h17"/><path d="m7 15 4-4 3 2 6-7"/>',
        "video": '<rect x="3" y="6" width="13" height="12" rx="2"/><path d="m16 10 5-3v10l-5-3"/>',
        "check": '<path d="m5 12 4 4L19 6"/>',
        "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
        "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
        "shield": '<path d="M12 22s8-4 8-11V5l-8-3-8 3v6c0 7 8 11 8 11Z"/><path d="m9 12 2 2 4-4"/>',
    }
    return (
        f'<svg aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" '
        f'fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
        f'stroke-linejoin="round">{paths[name]}</svg>'
    )


def feature_visual(kind: str) -> str:
    visuals = {
        "resume": """
          <div class="resume-sheet">
            <div class="sheet-heading"><span class="sheet-avatar"></span><span><b>Alex Morgan</b><i>Software engineer</i></span></div>
            <span class="sheet-line short"></span><span class="sheet-line"></span>
            <div class="skill-highlight"><b>Python</b><b>REST APIs</b><b>SQL</b></div>
            <span class="sheet-line"></span><span class="sheet-line short"></span>
          </div>
        """,
        "interview": """
          <div class="conversation">
            <span class="conversation-label">AI INTERVIEWER</span>
            <div class="bubble ai-bubble">How did you decide which approach to use?</div>
            <div class="bubble candidate-bubble">I compared the trade-offs and tested the simplest option first.</div>
          </div>
        """,
        "modes": """
          <div class="mode-preview">
            <div class="video-preview"><span class="video-avatar">AI</span><i>Video</i></div>
            <div class="text-preview"><span class="preview-dot"></span><b>Text chat</b><i>Choose your format</i></div>
          </div>
        """,
        "feedback": """
          <div class="feedback-preview">
            <div class="feedback-row good"><span>+</span><div><b>Clear ownership</b><i>You explained your contribution.</i></div></div>
            <div class="feedback-row next"><span>↗</span><div><b>Add the outcome</b><i>Include a measurable result.</i></div></div>
          </div>
        """,
        "skills": """
          <div class="skills-preview">
            <div class="skill-meter"><span>Python</span><b>In resume</b><i><em style="width:82%"></em></i></div>
            <div class="skill-meter"><span>Docker</span><b>Build next</b><i><em style="width:34%"></em></i></div>
            <div class="skill-meter"><span>Cloud</span><b>Build next</b><i><em style="width:18%"></em></i></div>
          </div>
        """,
        "project": """
          <div class="project-preview">
            <span class="project-kicker">PORTFOLIO BUILDER</span>
            <b>Student Management API</b>
            <span class="project-tags"><i>FastAPI</i><i>Docker</i><i>JWT</i></span>
            <small>Practice secure API design with a deployable project.</small>
          </div>
        """,
    }
    return visuals[kind]


def feature_block(number: str, title: str, description: str, kind: str, featured: bool = False) -> str:
    featured_class = " featured" if featured else ""
    return f"""
      <article class="feature-block{featured_class}">
        <div class="feature-copy">
          <span class="feature-number">{number}</span>
          <h3>{title}</h3>
          <p>{description}</p>
        </div>
        <div class="feature-visual {kind}-visual">{feature_visual(kind)}</div>
      </article>
    """


def render_header() -> str:
    return f"""
      <header class="landing-nav">
        <a class="brand-lockup" href="#top" aria-label="AI Interviewer home">
          <span class="brand-symbol"><svg aria-hidden="true" viewBox="0 0 32 32" fill="none">
            <path d="M5.5 7.5A3.5 3.5 0 0 1 9 4h14a3.5 3.5 0 0 1 3.5 3.5v10A3.5 3.5 0 0 1 23 21H14l-6.5 5v-5A3.5 3.5 0 0 1 5.5 17.5v-10Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>
            <path d="m16 8 .9 2.6 2.6.9-2.6.9L16 15l-.9-2.6-2.6-.9 2.6-.9L16 8Z" fill="currentColor"/>
          </svg></span>
          <span>AI Interviewer</span>
        </a>
        <nav class="desktop-links" aria-label="Main navigation">
          <a href="#top">Home</a><a href="#how-it-works">How It Works</a>
          <a href="#features">Features</a><a href="#why-us">Why AI Interviewer</a>
        </nav>
        <div class="account-links"><a href="/login">Log in</a><a href="/signup">Create account</a></div>
        <details class="mobile-menu">
          <summary aria-label="Open navigation"><span></span><span></span></summary>
          <nav aria-label="Mobile navigation">
            <a href="#top">Home</a><a href="#how-it-works">How It Works</a>
            <a href="#features">Features</a><a href="#why-us">Why AI Interviewer</a>
            <a href="/login">Log in</a><a href="/signup">Create account</a>
            <a href="/demo">Try Demo</a>
            <a href="/dashboard">Go to Dashboard →</a>
          </nav>
        </details>
        <a class="button button-blue nav-cta" href="/demo">Try Demo <span>↗</span></a>
      </header>
    """


def render_hero() -> str:
    return f"""
      <section class="hero-section section-wrap" id="top">
        <div class="hero-copy">
          <div class="announcement">{icon("spark", 15)} AI-Powered Interview Preparation</div>
          <h1>Your Next Interview Starts With <span>Better Practice.</span></h1>
          <div class="product-tagline">Practice Smarter. Interview Better. Get Hired.</div>
          <p class="hero-description">Turn your resume into a personalised interview experience. Practice with an AI interviewer, discover your skill gaps, and get actionable feedback to move closer to your dream job.</p>
          <div class="hero-actions">
            <a class="button button-blue button-large" href="/dashboard">Start Your Interview <span>→</span></a>
            <a class="button button-quiet button-large" href="#how-it-works">Explore How It Works</a>
            <a class="button button-demo button-large" href="/demo">Try Demo <span>↗</span></a>
          </div>
          <div class="trust-line"><span class="trust-check">{icon("check", 14)}</span> 5-minute practice sessions <i></i> Personalised AI feedback <i></i> Text &amp; Video interviews</div>
        </div>
        <div class="hero-product" aria-label="Illustrative interview and scorecard preview">
          <div class="preview-session">
            <div class="preview-topline"><span class="live-pill"><i></i> PRACTICE SESSION</span><span class="timer">{icon("chart", 14)} 04:32 remaining</span></div>
            <div class="interviewer-profile"><div class="interviewer-avatar"><span></span></div><div><b>Your AI interviewer</b><small>Product-minded · Supportive</small></div><span class="sound-bars"><i></i><i></i><i></i><i></i></span></div>
            <div class="preview-question"><span>QUESTION 03</span><p>Tell me about a challenging project you worked on and how you solved it.</p></div>
            <div class="session-progress"><span>Interview progress</span><b>3 of 5</b><i><em></em></i></div>
          </div>
          <div class="mini-scorecard">
            <div class="mini-score-head"><div><small>LIVE PREVIEW</small><b>Performance snapshot</b></div><span class="score-spark">{icon("chart", 17)}</span></div>
            <div class="mini-score-row"><span>Technical Skills</span><b>85%</b><i><em style="width:85%"></em></i></div>
            <div class="mini-score-row"><span>Communication</span><b>78%</b><i><em style="width:78%"></em></i></div>
            <div class="mini-score-row"><span>Problem Solving</span><b>90%</b><i><em style="width:90%"></em></i></div>
          </div>
          <div class="feedback-toast"><span class="toast-check">{icon("check", 15)}</span><p><b>Great explanation!</b><small>Try adding measurable results to strengthen your answer.</small></p></div>
        </div>
      </section>
    """


def render_value_strip() -> str:
    items = [
        ("chart", "5-Minute Interviews", "Practice without spending hours."),
        ("spark", "Resume-Aware AI", "Questions tailored to your experience."),
        ("video", "Text & Video Modes", "Choose your preferred interview style."),
        ("target", "Actionable Scorecards", "Know exactly what to improve."),
    ]
    return '<section class="value-strip"><div class="value-grid">' + "".join(
        f'<div class="value-item"><span class="value-icon">{icon(symbol, 21)}</span><div><b>{title}</b><small>{copy}</small></div></div>'
        for symbol, title, copy in items
    ) + "</div></section>"


def render_how_it_works() -> str:
    steps = [
        ("01", "user", "Tell Us About Yourself", "Enter your name and the job role you're preparing for. AI Interviewer uses your target role to personalise your practice session."),
        ("02", "file", "Upload Your Resume", "Upload your PDF resume. Our AI analyses your skills, education, projects, and experience to understand your professional background."),
        ("03", "video", "Meet Your AI Interviewer", "Choose between a text-based or video-based interview. Answer personalised questions in a realistic five-minute practice session."),
        ("04", "chart", "Get Your Scorecard", "Receive an overall performance score, detailed feedback on every answer, missing skills, and a personalised project recommendation."),
    ]
    cards = "".join(
        f'<article class="step-item"><div class="step-top"><span class="step-icon">{icon(symbol, 21)}</span><span class="step-number">STEP {number}</span></div><h3>{title}</h3><p>{copy}</p></article>'
        for number, symbol, title, copy in steps
    )
    return f"""
      <section class="section-wrap how-section" id="how-it-works">
        <div class="section-heading centered">
          <span class="eyebrow">A clearer path to confident</span>
          <h2>From Resume to Interview-Ready in <span>5 Minutes.</span></h2>
          <p>Your interview preparation journey is simple, personalised, and powered by AI.</p>
        </div>
        <div class="steps-grid">{cards}</div>
      </section>
    """


def render_features() -> str:
    blocks = [
        feature_block("01 / RESUME INTELLIGENCE", "Your experience, turned into better questions.", "Your resume becomes the foundation of your interview. AI analyses your experience, skills, education, and projects to generate relevant interview questions.", "resume", True),
        feature_block("02 / ADAPTIVE CONVERSATION", "A conversation that follows your answers.", "Practice with an AI interviewer that adapts questions to your target role and the details you share.", "interview"),
        feature_block("03 / YOUR FORMAT", "Text when you want focus. Video when you want presence.", "Choose the interview format that works best for you, with text as a complete practice alternative.", "modes"),
        feature_block("04 / CLEAR FEEDBACK", "Know what landed — and what to work on.", "Get detailed, answer-by-answer feedback that goes beyond a single overall score.", "feedback"),
        feature_block("05 / SKILL GAP FINDER", "See the skills your target role calls for.", "Compare your resume with role expectations and find skills and technologies worth developing.", "skills"),
        feature_block("06 / BUILD WHAT'S NEXT", "Turn a gap into a portfolio project.", "Get one personalised project recommendation to help close skill gaps and strengthen your portfolio.", "project"),
    ]
    return f"""
      <section class="section-wrap features-section" id="features">
        <div class="section-heading">
          <span class="eyebrow">Built around your next step</span>
          <h2>Everything You Need to Walk Into an Interview With Confidence.</h2>
          <p>More than just practice questions. Get personalised insights that help you understand where you stand and what to do next.</p>
        </div>
        <div class="feature-grid">{''.join(blocks)}</div>
      </section>
    """


def render_scorecard() -> str:
    categories = [
        ("Technical Knowledge", 85),
        ("Communication", 78),
        ("Problem Solving", 90),
        ("Role Relevance", 80),
    ]
    bars = "".join(
        f'<div class="score-category"><div><span>{name}</span><b>{score}<small>/100</small></b></div><i><em style="width:{score}%"></em></i></div>'
        for name, score in categories
    )
    return f"""
      <section class="score-section">
        <div class="section-wrap score-layout">
          <div class="score-copy">
            <span class="eyebrow">Feedback you can put to work</span>
            <h2>Know Where You Stand. <span>Understand How to Improve.</span></h2>
            <p>Your interview doesn't end with a score. Get a clear breakdown of your performance and practical steps to become a stronger candidate.</p>
            <div class="score-promise">{icon("shield", 20)} Feedback focuses on your answers — not appearance or identity.</div>
          </div>
          <div class="score-preview">
            <div class="score-card-head"><div><small>YOUR PRACTICE SCORECARD</small><b>Interview performance</b></div><span class="score-status">PRACTICE PREVIEW</span></div>
            <div class="score-main">
              <div class="score-number"><strong>82</strong><span>/100</span></div>
              <div><span class="performance-label"><i></i> Strong Performance</span><small class="fictional-note">Illustrative example — your results will vary</small></div>
            </div>
            <div class="score-categories">{bars}</div>
            <div class="answer-review">
              <div class="review-title"><span>{icon("chat", 17)}</span><b>Answer feedback</b></div>
              <p class="review-question">“How would you design a REST API for a student management system?”</p>
              <div class="review-insight strength"><b>What worked</b><span>Your answer demonstrated a good understanding of REST principles and endpoint organisation.</span></div>
              <div class="review-insight improve"><b>Try next</b><span>Explain your approach to authentication, validation, and error handling in more detail.</span></div>
            </div>
            <div class="score-lower">
              <div class="skill-gap"><small>SKILLS TO DEVELOP</small><span>Docker</span><span>CI/CD</span><span>Cloud Deployment</span></div>
              <div class="project-recommend"><small>RECOMMENDED NEXT PROJECT</small><b>Build a Production-Ready Student Management API</b><span>Create a secure REST API with JWT authentication, Docker deployment, and automated testing.</span></div>
            </div>
          </div>
        </div>
      </section>
    """


def render_comparison() -> str:
    traditional = [
        "Generic interview questions",
        "Limited personalisation",
        "Hard to identify specific weaknesses",
        "No structured answer-by-answer feedback",
        "Unclear next steps for improvement",
    ]
    with_ai = [
        "Questions tailored to your resume",
        "Personalised to your target job role",
        "Detailed feedback on every answer",
        "Highlights skills to develop",
        "Recommends one practical project to build next",
    ]
    rows = "".join(
        f'<div class="comparison-row"><span>{icon("check" if index == 0 else "arrow", 17)}</span><p>{left}</p><p>{right}</p></div>'
        for index, (left, right) in enumerate(zip(traditional, with_ai))
    )
    return f"""
      <section class="section-wrap comparison-section" id="why-us">
        <div class="section-heading centered">
          <span class="eyebrow">Practice with a purpose</span>
          <h2>Not Just Another Mock Interview.<br><span>A Personalised Path to Improvement.</span></h2>
        </div>
        <div class="comparison-table">
          <div class="comparison-head"><span></span><b>Traditional interview practice</b><b class="ai-heading">{icon("spark", 17)} AI Interviewer</b></div>
          {rows}
        </div>
      </section>
    """


def render_final_cta() -> str:
    return f"""
      <section class="final-cta">
        <div class="section-wrap cta-inner">
          <span class="eyebrow">Make your next five minutes count</span>
          <h2>Your Next Opportunity Deserves<br>Better Preparation.</h2>
          <p>Take five minutes to practise today. Discover your strengths, improve your answers, and build the skills your dream role demands.</p>
          <a class="button button-white button-large" href="/dashboard">Start Your Free Interview <span>→</span></a>
          <small>Choose text or video. Your interview journey starts here.</small>
        </div>
      </section>
    """


def render_footer() -> str:
    return f"""
      <footer class="landing-footer">
        <div class="section-wrap footer-main">
          <div class="footer-brand">
            <a class="brand-lockup" href="#top"><span class="brand-symbol"><svg aria-hidden="true" viewBox="0 0 32 32" fill="none">
              <path d="M5.5 7.5A3.5 3.5 0 0 1 9 4h14a3.5 3.5 0 0 1 3.5 3.5v10A3.5 3.5 0 0 1 23 21H14l-6.5 5v-5A3.5 3.5 0 0 1 5.5 17.5v-10Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>
              <path d="m16 8 .9 2.6 2.6.9-2.6.9L16 15l-.9-2.6-2.6-.9 2.6-.9L16 8Z" fill="currentColor"/>
            </svg></span><span>AI Interviewer</span></a>
            <p>Helping students prepare smarter and approach their next interview with confidence.</p>
          </div>
          <div class="footer-links"><b>Explore</b><a href="#top">Home</a><a href="#how-it-works">How It Works</a><a href="#features">Features</a><a href="/dashboard">Dashboard</a></div>
          <div class="footer-links"><b>Product</b><a href="#features">Resume Analysis</a><a href="#features">AI Interviews</a><a href="#scorecard">Performance Scorecards</a></div>
        </div>
        <div class="section-wrap footer-bottom"><span>© 2026 AI Interviewer. All rights reserved.</span><span>AI Interviewer is a practice and learning tool. Scores and recommendations are AI-generated and should be used as guidance.</span></div>
      </footer>
    """


def main() -> None:
    css = Path(__file__).with_name("landing.css").read_text(encoding="utf-8")
    page = "".join(
        (
            '<div class="landing-root">',
            render_header(),
            render_hero(),
            render_value_strip(),
            render_how_it_works(),
            render_features(),
            '<div id="scorecard"></div>',
            render_scorecard(),
            render_comparison(),
            render_final_cta(),
            render_footer(),
            "</div>",
        )
    )
    st.html(f"<style>{css}</style>{page}")


main()
