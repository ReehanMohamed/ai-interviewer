from fastapi import APIRouter, HTTPException

from app.repositories.session_repository import SessionRepository
from app.schemas.interview import InterviewCreate, AnswerRequest
from app.services.interview_service import InterviewService
from app.services.evaluation_service import EvaluationService
from app.services.avatar_service import AvatarService, AvatarUnavailableError


router = APIRouter(prefix="/interviews", tags=["interviews"])
repository = SessionRepository()
interview_service = InterviewService()
evaluation_service = EvaluationService()
avatar_service = AvatarService()


@router.post("")
def create_interview(payload: InterviewCreate):
    if not repository.get_candidate(payload.candidate_id):
        raise HTTPException(status_code=404, detail="Candidate not found.")
    resume = repository.get_resume(payload.resume_id)
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found.")
    if resume["processing_status"] != "COMPLETED":
        raise HTTPException(status_code=409, detail="Resume profile is not ready.")
    return repository.create_interview(
        payload.candidate_id,
        payload.resume_id,
        payload.mode,
        payload.difficulty,
        payload.question_limit,
    )


@router.get("/{interview_id}")
def get_interview(interview_id: str):
    interview = repository.get_interview(interview_id)
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found.")
    return {
        "interview": interview,
        "turns": repository.get_turns(interview_id),
        "report": repository.get_report(interview_id),
    }


@router.post("/{interview_id}/start")
async def start_interview(interview_id: str):
    try:
        result = await interview_service.start(interview_id)
        return result
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{interview_id}/answers")
async def submit_answer(interview_id: str, payload: AnswerRequest):
    try:
        return await interview_service.answer(interview_id, payload.question_id, payload.answer)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/{interview_id}/end")
async def end_interview(interview_id: str):
    try:
        state = await interview_service.end(interview_id)
        report = await evaluation_service.evaluate(interview_id)
        return {**state, "report": report}
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Evaluation failed. The transcript is saved and can be retried.") from exc


@router.delete("/{interview_id}")
def delete_interview(interview_id: str):
    interview = repository.get_interview(interview_id)
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found.")
    resume = repository.get_resume(interview["resume_id"]) if interview["resume_id"] else None
    if resume and resume["storage_key"]:
        from app.core.config import UPLOAD_DIR
        path = UPLOAD_DIR / resume["storage_key"]
        if path.exists():
            path.unlink()
    if not repository.delete_interview(interview_id):
        raise HTTPException(status_code=404, detail="Interview not found.")
    return {"deleted": True, "interview_id": interview_id}
