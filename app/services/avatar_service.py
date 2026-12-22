import re

from app.core.config import BEYOND_PRESENCE_AGENT_ID


class AvatarUnavailableError(RuntimeError):
    pass


class AvatarService:
    def create_session(self, interview_id: str, question: str) -> dict:
        agent_id = BEYOND_PRESENCE_AGENT_ID.strip()
        if not agent_id:
            raise AvatarUnavailableError(
                "Set BEYOND_PRESENCE_AGENT_ID in your .env file to the agent ID from Beyond Presence Studio."
            )
        if not re.fullmatch(r"[A-Za-z0-9_-]+", agent_id):
            raise AvatarUnavailableError(
                "BEYOND_PRESENCE_AGENT_ID contains unsupported characters. Copy the agent ID from Beyond Presence Studio."
            )
        return {
            "interview_id": interview_id,
            "provider": "Beyond Presence",
            "status": "ready",
            "room_url": f"https://bey.chat/{agent_id}",
            "question": question,
        }

    def end_session(self, interview_id: str) -> dict:
        return {"interview_id": interview_id, "status": "ended"}
