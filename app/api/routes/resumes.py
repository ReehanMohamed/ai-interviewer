from fastapi import APIRouter, HTTPException, UploadFile, File, Form

from app.repositories.session_repository import SessionRepository
from app.services.resume_service import ResumeService, ResumeValidationError
from app.services.llm_service import LLMService


router = APIRouter(prefix="/resumes", tags=["resumes"])
repository = SessionRepository()
resume_service = ResumeService()
llm_service = LLMService()


@router.post("")
async def upload_resume(candidate_id: str = Form(...), file: UploadFile = File(...)):
    if not repository.get_candidate(candidate_id):
        raise HTTPException(status_code=404, detail="Candidate not found.")
    data = await file.read()
    try:
        storage_key, text = resume_service.validate_and_extract(file.filename or "", file.content_type or "", data)
    except ResumeValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    resume = repository.create_resume(candidate_id, file.filename or "resume.pdf", storage_key, text)
    try:
        profile = await llm_service.analyze_resume(text)
        repository.update_resume_profile(resume["id"], profile.model_dump())
        return repository.get_resume(resume["id"])
    except Exception as exc:
        repository.fail_resume(resume["id"])
        raise HTTPException(status_code=502, detail="Resume text was extracted, but profile analysis failed. Please retry.") from exc


@router.get("/{resume_id}")
def get_resume(resume_id: str):
    resume = repository.get_resume(resume_id)
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found.")
    return resume
