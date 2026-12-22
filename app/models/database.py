import sqlite3
from contextlib import contextmanager
from app.core.config import DATABASE_PATH


DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)


def dict_factory(cursor, row):
    return {description[0]: cursor.description[index][0] for index, description in enumerate(row)}


@contextmanager
def get_db():
    connection = sqlite3.connect(DATABASE_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database():
    with get_db() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS candidates (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                target_role TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS resumes (
                id TEXT PRIMARY KEY,
                candidate_id TEXT NOT NULL,
                original_filename TEXT NOT NULL,
                storage_key TEXT,
                extracted_text TEXT,
                profile_json TEXT,
                processing_status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(candidate_id) REFERENCES candidates(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS interviews (
                id TEXT PRIMARY KEY,
                candidate_id TEXT NOT NULL,
                resume_id TEXT,
                mode TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                question_limit INTEGER NOT NULL,
                status TEXT NOT NULL,
                current_question_index INTEGER NOT NULL DEFAULT 0,
                started_at TEXT,
                ended_at TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY(candidate_id) REFERENCES candidates(id) ON DELETE CASCADE,
                FOREIGN KEY(resume_id) REFERENCES resumes(id) ON DELETE SET NULL
            );
            CREATE TABLE IF NOT EXISTS interview_turns (
                id TEXT PRIMARY KEY,
                interview_id TEXT NOT NULL,
                sequence_number INTEGER NOT NULL,
                speaker TEXT NOT NULL,
                content TEXT NOT NULL,
                question_type TEXT,
                question_id TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY(interview_id) REFERENCES interviews(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS evaluation_reports (
                id TEXT PRIMARY KEY,
                interview_id TEXT NOT NULL UNIQUE,
                overall_score INTEGER NOT NULL,
                category_scores_json TEXT NOT NULL,
                strengths_json TEXT NOT NULL,
                improvements_json TEXT NOT NULL,
                recommended_topics_json TEXT NOT NULL,
                question_feedback_json TEXT NOT NULL,
                summary TEXT NOT NULL,
                is_partial INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                FOREIGN KEY(interview_id) REFERENCES interviews(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                display_name TEXT NOT NULL,
                email TEXT NOT NULL COLLATE NOCASE UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS auth_sessions (
                token_hash TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS login_attempts (
                email TEXT PRIMARY KEY COLLATE NOCASE,
                failed_attempts INTEGER NOT NULL DEFAULT 0,
                locked_until TEXT,
                updated_at TEXT NOT NULL
            );
            """
        )


initialize_database()

