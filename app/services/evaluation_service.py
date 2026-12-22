from app.repositories.session_repository import SessionRepository
from app.services.llm_service import LLMService
from app.schemas.evaluation import EvaluationOutput


class EvaluationService:
    def __init__(self):
        self.repository = SessionRepository()
        self.llm = LLMService()

    async def evaluate(self, interview_id: str, retry: bool = False) -> dict:
        existing = self.repository.get_report(interview_id)
        if existing and not retry:
            return self.format_report(existing)

        interview = self.repository.get_interview(interview_id)
        if not interview:
            raise KeyError("Interview not found")
        candidate = self.repository.get_candidate(interview["candidate_id"])
        resume = self.repository.get_resume(interview["resume_id"]) if interview["resume_id"] else None
        turns = self.repository.get_turns(interview_id)
        answers_by_question = {}
        for turn in turns:
            if turn["speaker"] == "USER" and turn["question_id"]:
                answers_by_question[turn["question_id"]] = turn["content"]
        context = {
            "target_role": candidate["target_role"],
            "resume_profile": resume.get("profile") if resume else {},
            "turns": turns,
            "answers_by_question": answers_by_question,
        }
        output = await self.llm.evaluate(context)
        validated = EvaluationOutput.model_validate(output)
        expected = {
            "Technical/role knowledge": 30,
            "Relevance and completeness": 25,
            "Problem-solving and reasoning": 20,
            "Communication and structure": 15,
            "Use of evidence/examples": 10,
        }
        category_map = {category.name: category for category in validated.categories}
        category_payload = []
        for name, weight in expected.items():
            category = category_map.get(name)
            if category:
                score = max(0, min(100, category.score))
                feedback = category.feedback
            else:
                score = 0
                feedback = "No sufficient evidence was available for this category."
            category_payload.append({"name": name, "weight": weight, "score": score, "feedback": feedback})

        overall = round(sum(item["score"] * item["weight"] for item in category_payload) / 100)
        payload = {
            "overall_score": overall,
            "categories": category_payload,
            "strengths": validated.strengths,
            "improvements": validated.improvements,
            "recommended_topics": validated.recommended_topics,
            "question_feedback": [item.model_dump() for item in validated.question_feedback],
            "summary": validated.summary,
        }
        answered_count = len(answers_by_question)
        is_partial = answered_count < interview["question_limit"]
        saved = self.repository.save_report(interview_id, payload, is_partial=is_partial)
        return self.format_report(saved)

    def format_report(self, row: dict) -> dict:
        import json
        return {
            "id": row["id"],
            "interview_id": row["interview_id"],
            "overall_score": row["overall_score"],
            "categories": json.loads(row["category_scores_json"]),
            "strengths": json.loads(row["strengths_json"]),
            "improvements": json.loads(row["improvements_json"]),
            "recommended_topics": json.loads(row["recommended_topics_json"]),
            "question_feedback": json.loads(row["question_feedback_json"]),
            "summary": row["summary"],
            "is_partial": bool(row["is_partial"]),
            "created_at": row["created_at"],
        }
