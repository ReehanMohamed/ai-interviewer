import pytest

from app.repositories.auth_repository import DuplicateEmailError
from app.services.auth_service import AuthService, LoginRejectedError


class MemoryAuthRepository:
    def __init__(self):
        self.users = {}
        self.sessions = {}
        self.failures = {}

    def create_user_with_session(self, display_name, email, password_hash):
        if email in self.users:
            raise DuplicateEmailError("An account with this email already exists.")
        user = {
            "id": f"user-{len(self.users) + 1}",
            "display_name": display_name,
            "email": email,
            "password_hash": password_hash,
            "created_at": "2026-01-01T00:00:00+00:00",
        }
        self.users[email] = user
        token = f"session-{user['id']}-signup"
        self.sessions[token] = user["id"]
        return {key: value for key, value in user.items() if key != "password_hash"}, token

    def get_user_by_email(self, email):
        return self.users.get(email)

    def create_session(self, user_id):
        token = f"session-{user_id}-{len(self.sessions) + 1}"
        self.sessions[token] = user_id
        return token

    def get_user_for_session(self, token):
        user_id = self.sessions.get(token)
        return next((user for user in self.users.values() if user["id"] == user_id), None)

    def revoke_session(self, token):
        self.sessions.pop(token, None)

    def is_login_locked(self, email):
        return self.failures.get(email, 0) >= 5

    def record_failed_login(self, email):
        self.failures[email] = self.failures.get(email, 0) + 1

    def clear_failed_logins(self, email):
        self.failures.pop(email, None)


def test_account_creation_hashes_password_and_login_checks_credentials():
    repository = MemoryAuthRepository()
    service = AuthService(repository)
    user, _ = service.create_account("Taylor Morgan", "Taylor@example.com", "practice-pass-10")

    stored_hash = repository.users["taylor@example.com"]["password_hash"]
    assert user["email"] == "taylor@example.com"
    assert stored_hash != "practice-pass-10"
    assert AuthService._verify_password("practice-pass-10", stored_hash)
    assert not AuthService._verify_password("incorrect-password", stored_hash)

    logged_in_user, token = service.login("TAYLOR@example.com", "practice-pass-10")
    assert logged_in_user["id"] == user["id"]
    assert service.current_user(token)["email"] == "taylor@example.com"

    with pytest.raises(LoginRejectedError):
        service.login("taylor@example.com", "incorrect-password")


def test_account_creation_rejects_duplicate_email_case_insensitively():
    service = AuthService(MemoryAuthRepository())
    service.create_account("Taylor Morgan", "Taylor@example.com", "practice-pass-10")

    with pytest.raises(DuplicateEmailError):
        service.create_account("Taylor Morgan", "TAYLOR@example.com", "another-pass-10")
