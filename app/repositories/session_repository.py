import json
from datetime import datetime, timezone

from app.core.security import generate_id
from app.models.database import get_db


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def row_to_dict(row):
    return dict(row) if row is not None else None


class SessionRepository:
    def create_candidate(self, name: str, target_role: str) -> dict:
        candidate_id = generate_id("candidate")
        with get_db() as db:
            db.execute(
                "INSERT INTO candidates (id,name,target_role,created_at) VALUES (?,?,?,?)",
                (candidate_id, name.strip(), target_role.strip(), utc_now()),
            )
            return row_to_dict(db.execute("SELECT * FROM candidates WHERE id=?", (candidate_id,)).fetchone())

    def get_candidate(self, candidate_id: str):
        with get_db() as db:
            return row_to_dict(db.execute("SELECT * FROM candidates WHERE id=?", (candidate_id,)).fetchone())

    def create_resume(self, candidate_id: str, filename: str, storage_key: str, text: str) -> dict:
        resume_id = generate_id("resume")
        with get_db() as db:
            db.execute(
                "INSERT INTO resumes (id,candidate_id,original_filename,storage_key,extracted_text,profile_json,processing_status,created_at) VALUES (?,?,?,?,?,?,?,?)",
                (resume_id, candidate_id, filename, storage_key, text, None, "PROCESSING", utc_now()),
            )
            return row_to_dict(db.execute("SELECT * FROM resumes WHERE id=?", (resume_id,)).fetchone())

    def update_resume_profile(self, resume_id: str, profile: dict, status: str = "COMPLETED"):
        with get_db() as db:
            db.execute(
                "UPDATE resumes SET profile_json=?, processing_status=? WHERE id=?",
                (json.dumps(profile), status, resume_id),
            )

    def fail_resume(self, resume_id: str):
        with get_db() as db:
            db.execute("UPDATE resumes SET processing_status=? WHERE id=?", ("FAILED", resume_id))

    def get_resume(self, resume_id: str):
        with get_db() as db:
            resume = row_to_dict(db.execute("SELECT * FROM resumes WHERE id=?", (resume_id,)).fetchone())
            if resume and resume["profile_json"]:
                resume["profile"] = json.loads(resume["profile_json"])
            return resume

    def create_interview(self, candidate_id: str, resume_id: str, mode: str, difficulty: str, question_limit: int) -> dict:
        interview_id = generate_id("interview")
        with get_db() as db:
            db.execute(
                "INSERT INTO interviews (id,candidate_id,resume_id,mode,difficulty,question_limit,status,current_question_index,started_at,ended_at,created_at) VALUES (?,?,?,?,?,?,?,0,NULL,NULL,?)",
                (interview_id, candidate_id, resume_id, mode, difficulty, question_limit, "CREATED", utc_now()),
            )
            return row_to_dict(db.execute("SELECT * FROM interviews WHERE id=?", (interview_id,)).fetchone())

    def get_interview(self, interview_id: str):
        with get_db() as db:
            return row_to_dict(db.execute("SELECT * FROM interviews WHERE id=?", (interview_id,)).fetchone())

    def update_interview(self, interview_id: str, **fields):
        allowed = {"mode", "status", "current_question_index", "started_at", "ended_at"}
        values = [(key, value) for key, value in fields.items() if key in allowed]
        if not values:
            return self.get_interview(interview_id)
        set_clause = ",".join(f"{key}=?" for key, _ in values)
        params = [value for _, value in values] + [interview_id]
        with get_db() as db:
            db.execute(f"UPDATE interviews SET {set_clause} WHERE id=?", params)
            return row_to_dict(db.execute("SELECT * FROM interviews WHERE id=?", (interview_id,)).fetchone())

    def add_turn(self, interview_id: str, speaker: str, content: str, question_type=None, question_id=None) -> dict:
        with get_db() as db:
            next_sequence = db.execute(
                "SELECT COALESCE(MAX(sequence_number),0)+1 FROM interview_turns WHERE interview_id=?",
                (interview_id,),
            ).fetchone()[0]
            turn_id = generate_id("turn")
            db.execute(
                "INSERT INTO interview_turns (id,interview_id,sequence_number,speaker,content,question_type,question_id,created_at) VALUES (?,?,?,?,?,?,?,?)",
                (turn_id, interview_id, next_sequence, speaker, content, question_type, question_id, utc_now()),
            )
            return row_to_dict(db.execute("SELECT * FROM interview_turns WHERE id=?", (turn_id,)).fetchone())

    def get_turns(self, interview_id: str):
        with get_db() as db:
            return [row_to_dict(row) for row in db.execute(
                "SELECT * FROM interview_turns WHERE interview_id=? ORDER BY sequence_number",
                (interview_id,),
            )]

    def save_report(self, interview_id: str, output: dict, is_partial: bool = False) -> dict:
        report_id = generate_id("report")
        with get_db() as db:
            db.execute(
                """INSERT INTO evaluation_reports
                (id,interview_id,overall_score,category_scores_json,strengths_json,improvements_json,recommended_topics_json,question_feedback_json,summary,is_partial,created_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    report_id,
                    interview_id,
                    output["overall_score"],
                    json.dumps(output["categories"]),
                    json.dumps(output["strengths"]),
                    json.dumps(output["improvements"]),
                    json.dumps(output["recommended_topics"]),
                    json.dumps(output["question_feedback"]),
                    output["summary"],
                    1 if is_partial else 0,
                    utc_now(),
                ),
            )
            return row_to_dict(db.execute("SELECT * FROM evaluation_reports WHERE interview_id=?", (interview_id,)).fetchone())

    def get_report(self, interview_id: str):
        with get_db() as db:
            return row_to_dict(db.execute("SELECT * FROM evaluation_reports WHERE interview_id=?", (interview_id,)).fetchone())

    def delete_interview(self, interview_id: str):
        with get_db() as db:
            interview = row_to_dict(db.execute("SELECT * FROM interviews WHERE id=?", (interview_id,)).fetchone())
            if not interview:
                return False
            resume = row_to_dict(db.execute("SELECT * FROM resumes WHERE id=?", (interview["resume_id"],)).fetchone()) if interview["resume_id"] else None
            db.execute("DELETE FROM interviews WHERE id=?", (interview_id,))
            if resume:
                db.execute("DELETE FROM resumes WHERE id=?", (resume["id"],))
                db.execute("DELETE FROM candidates WHERE id=?", (resume["candidate_id"],))
            return True
