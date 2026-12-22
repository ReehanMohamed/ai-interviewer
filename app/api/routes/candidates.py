from fastapi import APIRouter, HTTPException
from app.repositories.session_repository import SessionRepository
from app.schemas.candidate import CandidateCreate


router = APIRouter(prefix="/candidates", tags=["candidates"])
repository = SessionRepository()


@router.post("")
def create_candidate(payload: CandidateCreate):
    candidate = repository.create_candidate(payload.name, payload.target_role)
    if not candidate:
        raise HTTPException(status_code=500, detail="Candidate could not be created.")
    return candidate
