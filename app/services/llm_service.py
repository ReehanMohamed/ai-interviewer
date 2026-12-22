import json
from pathlib import Path
from typing import Any

import httpx

from app.core.config import GROQ_API_KEY, GROQ_MODEL
from app.schemas.evaluation import EvaluationOutput
from app.schemas.interview import ResumeProfile


PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"


def load_prompt(name: str) -> str:
    return (PROMPTS_DIR / name).read_text(encoding="utf-8")


class ProviderError(RuntimeError):
    pass


class LLMService:
    def __init__(self):
        self.api_key = GROQ_API_KEY
        self.model = GROQ_MODEL

    async def complete(self, system_prompt: str, user_payload: dict[str, Any]) -> dict[str, Any]:
        if not self.api_key:
            raise ProviderError("Groq is not configured. Using the local demonstration fallback.")

        for attempt in range(2):
            try:
                async with httpx.AsyncClient(timeout=12.0) as client:
                    response = await client.post(
                        "https://api.groq.com/openai/v1/chat/completions",
                        headers={
                            "Authorization": f"Bearer {self.api_key}",
                            "Content-Type": "application/json",
                        },
                        json={
                            "model": self.model,
                            "messages": [
                                {"role": "system", "content": system_prompt},
                                {"role": "user", "content": json.dumps(user_payload)},
                            ],
                            "temperature": 0.3,
                            "response_format": {"type": "json_object"},
                        },
                    )
                if response.status_code == 429:
                    raise ProviderError("Groq rate limit reached. Wait briefly and retry.")
                if response.status_code >= 400:
                    raise ProviderError("The AI provider temporarily rejected the request.")
                data = response.json()
                content = data["choices"][0]["message"]["content"]
                return json.loads(content)
            except ProviderError:
                raise
            except (httpx.TimeoutException, httpx.HTTPError, KeyError, json.JSONDecodeError):
                if attempt == 1:
                    raise ProviderError("The AI provider timed out or returned invalid data. Please retry.")
        raise ProviderError("The AI provider is unavailable.")

    async def analyze_resume(self, resume_text: str) -> ResumeProfile:
        try:
            result = await self.complete(
                load_prompt("resume_analysis.txt"),
                {"resume_text": resume_text[:30000]},
            )
            return ResumeProfile.model_validate(result)
        except ProviderError:
            return self._fallback_profile(resume_text)

    def _fallback_profile(self, text: str) -> ResumeProfile:
        common = [
            "Python", "JavaScript", "TypeScript", "React", "FastAPI", "Django",
            "SQL", "PostgreSQL", "Docker", "AWS", "Git", "REST", "Machine Learning",
            "Java", "C++", "Data Analysis",
        ]
        lower = text.lower()
        skills = [item for item in common if item.lower() in lower]
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        return ResumeProfile(
            skills=skills[:12],
            education=[],
            work_experience=[],
            projects=[],
            certifications=[],
            achievements=[],
            potential_topics=skills[:6] or ["Programming fundamentals", "Role-specific scenarios"],
        )

    async def create_question(self, context: dict[str, Any]) -> dict[str, str]:
        try:
            result = await self.complete(load_prompt("interviewer.txt"), context)
            question = str(result.get("question", "")).strip()
            if not question:
                raise ProviderError("The interviewer returned an empty question.")
            return {"question": question, "question_type": str(result.get("question_type", "Role knowledge"))}
        except ProviderError:
            return self._fallback_question(context)

    def _fallback_question(self, context: dict[str, Any]) -> dict[str, str]:
        role = context.get("target_role", "candidate")
        index = int(context.get("question_index", 0))
        profile = context.get("resume_profile", {})
        skills = profile.get("skills", []) if isinstance(profile, dict) else []
        templates = [
            ("Role knowledge", f"Tell me about a project that demonstrates your readiness for a {role} role."),
            ("Technical", f"Which of your technical skills would you rely on most for {role}, and why?"),
            ("Problem-solving", "Describe a difficult technical problem you solved. What was your approach and outcome?"),
            ("Behavioural", "Tell me about a time you had to communicate a complex idea to a teammate or stakeholder."),
            ("Project experience", "Which project from your resume are you most proud of, and what measurable contribution did you make?"),
        ]
        if skills:
            templates.append(("Technical", f"How have you used {skills[index % len(skills)]} in a practical project?"))
        kind, question = templates[index % len(templates)]
        return {"question": question, "question_type": kind}

    async def evaluate(self, context: dict[str, Any]) -> EvaluationOutput:
        try:
            result = await self.complete(load_prompt("evaluation.txt"), context)
            return EvaluationOutput.model_validate(result)
        except ProviderError:
            return self._fallback_evaluation(context)
        except Exception:
            return self._fallback_evaluation(context)

    def _fallback_evaluation(self, context: dict[str, Any]) -> EvaluationOutput:
        turns = context.get("turns", [])
        answers = [str(t["content"]) for t in turns if t.get("speaker") == "USER"]
        if not answers:
            avg = 20
        else:
            lengths = [len(answer.split()) for answer in answers]
            avg = min(82, max(35, int(sum(lengths) / len(lengths) * 3)))
        evidence = "Specific evidence" if any(len(a.split()) >= 20 for a in answers) else "Limited supporting evidence"
        categories = [
            ("Technical/role knowledge", 30, max(20, min(85, avg))),
            ("Relevance and completeness", 25, max(25, min(88, avg + 3))),
            ("Problem-solving and reasoning", 20, max(20, min(85, avg))),
            ("Communication and structure", 15, max(30, min(90, avg + 5))),
            ("Use of evidence/examples", 10, max(20, min(85, avg - 5))),
        ]
        from app.schemas.evaluation import CategoryScore, QuestionFeedback
        return EvaluationOutput(
            categories=[CategoryScore(name=n, weight=w, score=s, feedback=evidence) for n, w, s in categories],
            strengths=["The candidate provided relevant responses." if answers else "The candidate engaged with the practice format."],
            improvements=["Add concrete examples and measurable outcomes."],
            recommended_topics=["Role-specific fundamentals", "STAR interview method", "Technical problem walkthroughs"],
            question_feedback=[
                QuestionFeedback(
                    question=str(t["content"]),
                    answer=str(next_answer),
                    feedback="Use a specific example, state your contribution, and explain the result.",
                    improved_answer_outline="Situation -> Your responsibility -> Actions -> Measured result",
                )
                for t in turns if t.get("speaker") == "AI"
                for next_answer in [context.get("answers_by_question", {}).get(t.get("question_id"), "")]
                if next_answer
            ],
            summary="This practice score is a coaching estimate based only on the submitted answers, not a hiring judgement.",
        )
