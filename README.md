# InterviewLab — AI Interviewer

A resume-aware practice interview application with a Streamlit UI, FastAPI REST API, SQLite, and Groq integration.

## Features

- Candidate and target-role collection
- PDF validation and selectable-text extraction
- Structured resume profile with evidence-grounded prompts
- Text interview chat with persistent session turns
- Configurable difficulty and 5, 8, or 10 questions
- Embedded Beyond Presence managed-agent room for video interviews
- Backend-calculated weighted coaching score
- Strengths, improvements, study topics, and answer feedback
- Session deletion and resume-file cleanup

## Setup

Install the requirements and run the Streamlit landing page and dashboard:

```powershell
cd D:\AppliedwithAI\AIInterviewer
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m streamlit run run_streamlit.py
```

Open http://localhost:8501. Create an account or sign in to access the dashboard. The public **Try Demo** route opens the existing interview workflow without an account. Start the website through `run_streamlit.py`; it applies the account gate to the dashboard. The REST API can be started separately for local development with:

```powershell
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Groq is optional for local demonstration. Without `GROQ_API_KEY`, the app uses deterministic local fallbacks. Add a current Groq key and model to `.env` to enable provider-powered resume analysis, questions, and reports.

To test video interviews, create or select a managed agent in [Beyond Presence Studio](https://bey.studio/agents), copy its agent ID from the agent's embed/direct conversation URL, and set `BEYOND_PRESENCE_AGENT_ID` in `.env`. Restart Streamlit after changing `.env`. The app embeds the managed room at `https://bey.chat/{agent-id}` and requests camera/microphone permission in the browser. The agent runs independently; enter your spoken answer in the app's answer field as well if you want it included in this app's transcript and scorecard.

## Accounts and demo access

- Accounts use a unique, case-insensitive email address and a password of 10–128 characters.
- Passwords are stored as salted PBKDF2-HMAC-SHA256 hashes, never as plaintext.
- Sign-in sessions are random, server-validated tokens with a 14-day expiry; only their hashes are persisted.
- Five unsuccessful sign-in attempts temporarily lock that email for 15 minutes.
- The **Try Demo** links bypass account creation and open the same interview workflow without creating a demo account.
- The standalone FastAPI routes are not covered by the Streamlit sign-in gate; keep that development API private unless API authentication is added separately.

## Environment

| Variable | Purpose |
|---|---|
| `GROQ_API_KEY` | Groq API key |
| `GROQ_MODEL` | Groq chat model |
| `BEYOND_PRESENCE_AGENT_ID` | Beyond Presence Studio managed-agent ID required for video mode |
| `MAX_UPLOAD_MB` | Upload limit, default 5 MB |
| `MAX_PDF_PAGES` | PDF page limit, default 100 |
| `DATABASE_PATH` | SQLite database path |

## API

The FastAPI REST API uses the `/api/v1` base path:

- `POST /api/v1/candidates`
- `POST /api/v1/resumes`
- `GET /api/v1/resumes/{resume_id}`
- `POST /api/v1/interviews`
- `GET /api/v1/interviews/{interview_id}`
- `POST /api/v1/interviews/{interview_id}/start`
- `POST /api/v1/interviews/{interview_id}/answers`
- `POST /api/v1/interviews/{interview_id}/end`
- `GET /api/v1/interviews/{interview_id}/report`
- `DELETE /api/v1/interviews/{interview_id}`
- `POST /api/v1/interviews/{interview_id}/avatar/session`
- `POST /api/v1/interviews/{interview_id}/avatar/end`

## Testing

```powershell
python -m pytest -q
```

## Privacy

This is a coaching tool, not an employment decision system. Interview answers and resumes are sent to Groq only when Groq is configured. API keys remain in the backend environment.
