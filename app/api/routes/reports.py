from fastapi import APIRouter, HTTPException

from app.repositories.session_repository import SessionRepository
from app.services.evaluation_service import EvaluationService


router = APIRouter(prefix="/interviews", tags=["reports"])
repository = SessionRepository()
evaluation_service = EvaluationService()


@router.get("/{interview_id}/report")
async def get_report(interview_id: str, retry: bool = False):
    if not repository.get_interview(interview_id):
        raise HTTPException(status_code=404, detail="Interview not found.")
    existing = repository.get_report(interview_id)
    if existing and not retry:
        return evaluation_service.format_report(existing)
    try:
        return await evaluation_service.evaluate(interview_id, retry=retry)
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Evaluation could not be generated. The transcript is preserved.") from exc
