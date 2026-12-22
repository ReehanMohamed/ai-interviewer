import pytest

from app.services import avatar_service
from app.services.avatar_service import AvatarService, AvatarUnavailableError


def test_managed_agent_session_returns_bey_chat_room(monkeypatch):
    monkeypatch.setattr(avatar_service, "BEYOND_PRESENCE_AGENT_ID", "agent-123")

    session = AvatarService().create_session("interview-1", "Tell me about your experience.")

    assert session["room_url"] == "https://bey.chat/agent-123"
    assert session["status"] == "ready"
    assert session["question"] == "Tell me about your experience."


@pytest.mark.parametrize("agent_id", ["", "agent/other", "https://example.com"])
def test_managed_agent_requires_a_safe_agent_id(monkeypatch, agent_id):
    monkeypatch.setattr(avatar_service, "BEYOND_PRESENCE_AGENT_ID", agent_id)

    with pytest.raises(AvatarUnavailableError):
        AvatarService().create_session("interview-1", "")
