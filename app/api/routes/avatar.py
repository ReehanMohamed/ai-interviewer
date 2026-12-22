from fastapi import APIRouter, HTTPException

from app.repositories.session_repository import SessionRepository
from app.services.avatar_service import AvatarService, AvatarUnavailableError


router = APIRouter(prefix="/interviews", tags=["avatar"])
repository = SessionRepository()
avatar_service = AvatarService()


@router.post("/{interview_id}/avatar/session")
def start_avatar_session(interview_id: str):
    interview = repository.get_interview(interview_id)
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found.")
    turns = repository.get_turns(interview_id)
    question = next((turn["content"] for turn in reversed(turns) if turn["speaker"] == "AI"), "")
    try:
        return avatar_service.create_session(interview_id, question)
    except AvatarUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post("/{interview_id}/avatar/end")
def end_avatar_session(interview_id: str):
    if not repository.get_interview(interview_id):
        raise HTTPException(status_code=404, detail="Interview not found.")
    return avatar_service.end_session(interview_id)
