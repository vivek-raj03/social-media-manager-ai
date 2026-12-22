import json
import uuid
from pathlib import Path
from app.core.config import settings


def _path(list_id: str) -> Path:
    return Path(settings.recipient_store_dir) / f"{list_id}.json"


def save_list(user_id: str, recipients: list[dict]) -> str:
    list_id = uuid.uuid4().hex
    Path(settings.recipient_store_dir).mkdir(parents=True, exist_ok=True)
    _path(list_id).write_text(
        json.dumps({"user_id": user_id, "recipients": recipients}), encoding="utf-8"
    )
    return list_id


def load_list(user_id: str, list_id: str) -> list[dict]:
    """Ownership check: a user can only load their own list."""
    if not list_id.isalnum():
        raise ValueError("Invalid recipient list id")
    data = json.loads(_path(list_id).read_text(encoding="utf-8"))
    if data["user_id"] != user_id:
        raise PermissionError("Recipient list does not belong to this user")
    return data["recipients"]