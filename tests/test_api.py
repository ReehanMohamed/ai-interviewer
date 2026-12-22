from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_candidate_validation():
    response = client.post("/api/v1/candidates", json={"name": "", "target_role": ""})
    assert response.status_code == 422
    assert response.json()["error"] == "validation_error"


def test_create_candidate_and_resume_rejection():
    candidate = client.post(
        "/api/v1/candidates",
        json={"name": "Test Candidate", "target_role": "Junior Python Developer"},
    )
    assert candidate.status_code == 200
    candidate_id = candidate.json()["id"]
    response = client.post(
        "/api/v1/resumes",
        data={"candidate_id": candidate_id},
        files={"file": ("notes.txt", b"not a pdf", "text/plain")},
    )
    assert response.status_code == 422
    assert "PDF" in response.json()["detail"]
