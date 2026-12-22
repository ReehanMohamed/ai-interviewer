import hashlib
import hmac
import re
import secrets

from app.repositories.auth_repository import AuthRepository, DuplicateEmailError


EMAIL_PATTERN = re.compile(r"^[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}$", re.IGNORECASE)
PASSWORD_MIN_LENGTH = 10
PASSWORD_MAX_LENGTH = 128
PBKDF2_ITERATIONS = 600_000
_DUMMY_SALT = bytes.fromhex("0b6d2fb923ad98c7f54fdc845d581a29")
_DUMMY_HASH = hashlib.pbkdf2_hmac(
    "sha256",
    b"not-a-real-user-password",
    _DUMMY_SALT,
    PBKDF2_ITERATIONS,
)


class AuthValidationError(ValueError):
    pass


class LoginRejectedError(ValueError):
    pass


class AuthService:
    def __init__(self, repository: AuthRepository | None = None):
        self.repository = repository or AuthRepository()

    @staticmethod
    def normalize_email(email: str) -> str:
        normalized = email.strip().casefold()
        if len(normalized) > 254 or not EMAIL_PATTERN.fullmatch(normalized):
            raise AuthValidationError("Enter a valid email address.")
        return normalized

    @staticmethod
    def _hash_password(password: str, salt: bytes | None = None) -> str:
        salt = salt or secrets.token_bytes(16)
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            PBKDF2_ITERATIONS,
        )
        return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt.hex()}${digest.hex()}"

    @staticmethod
    def _verify_password(password: str, stored_hash: str) -> bool:
        try:
            algorithm, iterations, salt_hex, digest_hex = stored_hash.split("$")
            if algorithm != "pbkdf2_sha256":
                return False
            derived = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                bytes.fromhex(salt_hex),
                int(iterations),
            )
            return hmac.compare_digest(derived.hex(), digest_hex)
        except (ValueError, TypeError):
            return False

    def create_account(self, display_name: str, email: str, password: str) -> tuple[dict, str]:
        name = display_name.strip()
        if not 2 <= len(name) <= 100:
            raise AuthValidationError("Name must be between 2 and 100 characters.")
        normalized_email = self.normalize_email(email)
        if not PASSWORD_MIN_LENGTH <= len(password) <= PASSWORD_MAX_LENGTH:
            raise AuthValidationError(
                f"Password must be between {PASSWORD_MIN_LENGTH} and {PASSWORD_MAX_LENGTH} characters."
            )
        return self.repository.create_user_with_session(
            name,
            normalized_email,
            self._hash_password(password),
        )

    def login(self, email: str, password: str) -> tuple[dict, str]:
        try:
            normalized_email = self.normalize_email(email)
        except AuthValidationError:
            normalized_email = email.strip().casefold()[:254]

        rejected = LoginRejectedError(
            "Email or password is incorrect, or sign-in is temporarily locked. Try again later."
        )
        if not normalized_email or len(password) > PASSWORD_MAX_LENGTH:
            raise rejected
        if self.repository.is_login_locked(normalized_email):
            raise rejected

        user = self.repository.get_user_by_email(normalized_email)
        if user:
            valid = self._verify_password(password, user["password_hash"])
        else:
            derived = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                _DUMMY_SALT,
                PBKDF2_ITERATIONS,
            )
            valid = hmac.compare_digest(derived, _DUMMY_HASH)

        if not user or not valid:
            self.repository.record_failed_login(normalized_email)
            raise rejected

        self.repository.clear_failed_logins(normalized_email)
        token = self.repository.create_session(user["id"])
        return (
            {
                "id": user["id"],
                "display_name": user["display_name"],
                "email": user["email"],
                "created_at": user["created_at"],
            },
            token,
        )

    def current_user(self, token: str | None) -> dict | None:
        if not token:
            return None
        return self.repository.get_user_for_session(token)

    def logout(self, token: str | None) -> None:
        if token:
            self.repository.revoke_session(token)
