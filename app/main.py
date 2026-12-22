from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import CORS_ORIGINS
from app.models.database import initialize_database
from app.api.routes import candidates, resumes, interviews, reports, avatar


app = FastAPI(
    title="AI Interviewer",
    description="Resume-aware practice interview coach",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(candidates.router, prefix="/api/v1")
app.include_router(resumes.router, prefix="/api/v1")
app.include_router(interviews.router, prefix="/api/v1")
app.include_router(reports.router, prefix="/api/v1")
app.include_router(avatar.router, prefix="/api/v1")


@app.get("/api/v1/health")
def health():
    return {"status": "ok", "service": "AI Interviewer"}


@app.on_event("startup")
def startup():
    initialize_database()


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    fields = {}
    for error in exc.errors():
        location = ".".join(str(part) for part in error["loc"])
        fields[location] = error["msg"]
    return JSONResponse(
        status_code=422,
        content={"error": "validation_error", "message": "Please correct the highlighted fields.", "fields": fields},
    )


@app.exception_handler(Exception)
async def internal_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"error": "internal_error", "message": "An unexpected error occurred. Please retry."},
    )


