from app.repositories.session_repository import SessionRepository
from app.services.llm_service import LLMService


class InterviewService:
    def __init__(self):
        self.repository = SessionRepository()
        self.llm = LLMService()

    async def start(self, interview_id: str) -> dict:
        interview = self.repository.get_interview(interview_id)
        if not interview:
            raise KeyError("Interview not found")
        if interview["status"] == "COMPLETED":
            return {"interview": interview, "turns": self.repository.get_turns(interview_id)}
        candidate = self.repository.get_candidate(interview["candidate_id"])
        resume = self.repository.get_resume(interview["resume_id"]) if interview["resume_id"] else None
        profile = resume.get("profile") if resume else {}
        context = {
            "target_role": candidate["target_role"],
            "difficulty": interview["difficulty"],
            "resume_profile": profile or {},
            "question_index": interview["current_question_index"],
            "prior_turns": self.repository.get_turns(interview_id)[-8:],
        }
        generated = await self.llm.create_question(context)
        question_id = f"q_{interview['current_question_index'] + 1:03d}"
        turn = self.repository.add_turn(
            interview_id,
            "AI",
            generated["question"],
            generated["question_type"],
            question_id,
        )
        updated = self.repository.update_interview(
            interview_id,
            status="IN_PROGRESS",
            started_at=interview["started_at"] or __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
            current_question_index=interview["current_question_index"] + 1,
        )
        return {"interview": updated, "question": generated["question"], "question_id": question_id, "turn": turn}

    async def answer(self, interview_id: str, question_id: str, answer: str) -> dict:
        interview = self.repository.get_interview(interview_id)
        if not interview:
            raise KeyError("Interview not found")
        if interview["status"] == "COMPLETED":
            raise ValueError("This interview is already completed.")
        turns = self.repository.get_turns(interview_id)
        existing = next((turn for turn in turns if turn["speaker"] == "USER" and turn["question_id"] == question_id), None)
        if existing:
            ai_turn = next((turn for turn in turns if turn["speaker"] == "AI" and turn["question_id"] == question_id), None)
            return {"duplicate": True, "question": ai_turn["content"] if ai_turn else None, "question_id": ai_turn["question_id"] if ai_turn else None}

        self.repository.add_turn(interview_id, "USER", answer.strip(), question_id=question_id)
        if interview["current_question_index"] >= interview["question_limit"]:
            return await self.end(interview_id)

        candidate = self.repository.get_candidate(interview["candidate_id"])
        resume = self.repository.get_resume(interview["resume_id"]) if interview["resume_id"] else None
        context = {
            "target_role": candidate["target_role"],
            "difficulty": interview["difficulty"],
            "resume_profile": resume.get("profile") if resume else {},
            "question_index": interview["current_question_index"],
            "prior_turns": self.repository.get_turns(interview_id)[-10:],
            "latest_answer": answer,
        }
        generated = await self.llm.create_question(context)
        next_index = interview["current_question_index"] + 1
        question_id = f"q_{next_index:03d}"
        turn = self.repository.add_turn(interview_id, "AI", generated["question"], generated["question_type"], question_id)
        updated = self.repository.update_interview(interview_id, current_question_index=next_index)
        return {"duplicate": False, "interview": updated, "question": generated["question"], "question_id": question_id, "turn": turn}

    async def end(self, interview_id: str) -> dict:
        interview = self.repository.get_interview(interview_id)
        if not interview:
            raise KeyError("Interview not found")
        candidate = self.repository.get_candidate(interview["candidate_id"])
        resume = self.repository.get_resume(interview["resume_id"]) if interview["resume_id"] else None
        turns = self.repository.get_turns(interview_id)
        self.repository.update_interview(
            interview_id,
            status="COMPLETED",
            ended_at=__import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
        )
        return {"completed": True, "interview": self.repository.get_interview(interview_id), "turns": turns}
