import hashlib
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone

from app.core.security import generate_id
from app.models.database import get_db


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def timestamp(value: datetime) -> str:
    return value.isoformat()


def token_digest(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


class DuplicateEmailError(ValueError):
    pass


class AuthRepository:
    def create_user_with_session(self, display_name: str, email: str, password_hash: str) -> tuple[dict, str]:
        user_id = generate_id("user")
        now = utc_now()
        created_at = timestamp(now)
        token = secrets.token_urlsafe(32)
        try:
            with get_db() as db:
                db.execute(
                    "INSERT INTO users (id,display_name,email,password_hash,created_at) VALUES (?,?,?,?,?)",
                    (user_id, display_name, email, password_hash, created_at),
                )
                db.execute(
                    "INSERT INTO auth_sessions (token_hash,user_id,expires_at,created_at) VALUES (?,?,?,?)",
                    (
                        token_digest(token),
                        user_id,
                        timestamp(now + timedelta(days=14)),
                        created_at,
                    ),
                )
        except sqlite3.IntegrityError as exc:
            raise DuplicateEmailError("An account with this email already exists.") from exc
        return (
            {
                "id": user_id,
                "display_name": display_name,
                "email": email,
                "created_at": created_at,
            },
            token,
        )

    def get_user_by_email(self, email: str) -> dict | None:
        with get_db() as db:
            row = db.execute(
                "SELECT id,display_name,email,password_hash,created_at FROM users WHERE email=?",
                (email,),
            ).fetchone()
            return dict(row) if row else None

    def create_session(self, user_id: str, lifetime_days: int = 14) -> str:
        token = secrets.token_urlsafe(32)
        now = utc_now()
        with get_db() as db:
            db.execute(
                "INSERT INTO auth_sessions (token_hash,user_id,expires_at,created_at) VALUES (?,?,?,?)",
                (
                    token_digest(token),
                    user_id,
                    timestamp(now + timedelta(days=lifetime_days)),
                    timestamp(now),
                ),
            )
        return token

    def get_user_for_session(self, token: str) -> dict | None:
        token_hash = token_digest(token)
        now = timestamp(utc_now())
        with get_db() as db:
            row = db.execute(
                """SELECT users.id,users.display_name,users.email,users.created_at,
                          auth_sessions.expires_at
                   FROM auth_sessions
                   JOIN users ON users.id=auth_sessions.user_id
                   WHERE auth_sessions.token_hash=? AND auth_sessions.expires_at>?""",
                (token_hash, now),
            ).fetchone()
            if row:
                return dict(row)
            db.execute("DELETE FROM auth_sessions WHERE token_hash=?", (token_hash,))
            return None

    def revoke_session(self, token: str) -> None:
        with get_db() as db:
            db.execute("DELETE FROM auth_sessions WHERE token_hash=?", (token_digest(token),))

    def is_login_locked(self, email: str) -> bool:
        with get_db() as db:
            row = db.execute(
                "SELECT locked_until FROM login_attempts WHERE email=?",
                (email,),
            ).fetchone()
        return bool(row and row["locked_until"] and row["locked_until"] > timestamp(utc_now()))

    def record_failed_login(self, email: str, max_attempts: int = 5, lock_minutes: int = 15) -> None:
        now = utc_now()
        now_text = timestamp(now)
        with get_db() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT failed_attempts,locked_until FROM login_attempts WHERE email=?",
                (email,),
            ).fetchone()
            failures = row["failed_attempts"] if row else 0
            if row and row["locked_until"] and row["locked_until"] <= now_text:
                failures = 0
            failures += 1
            locked_until = timestamp(now + timedelta(minutes=lock_minutes)) if failures >= max_attempts else None
            db.execute(
                """INSERT INTO login_attempts (email,failed_attempts,locked_until,updated_at)
                   VALUES (?,?,?,?)
                   ON CONFLICT(email) DO UPDATE SET
                     failed_attempts=excluded.failed_attempts,
                     locked_until=excluded.locked_until,
                     updated_at=excluded.updated_at""",
                (email, failures, locked_until, now_text),
            )

    def clear_failed_logins(self, email: str) -> None:
        with get_db() as db:
            db.execute("DELETE FROM login_attempts WHERE email=?", (email,))
