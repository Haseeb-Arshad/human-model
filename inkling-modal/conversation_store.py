"""Private local conversation files; writes are atomic and never delete history."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import uuid

HISTORY_DIR = Path(__file__).resolve().parent / "conversation-history"


def now():
    return datetime.now(timezone.utc).isoformat()


def new_session():
    stamp = now()
    return {"id": uuid.uuid4().hex, "created": stamp, "updated": stamp,
            "model": "book", "pdf_path": None, "draft": "", "events": []}


def save(session, directory=HISTORY_DIR):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    identifier = session["id"]
    if len(identifier) != 32 or any(ch not in "0123456789abcdef" for ch in identifier):
        raise ValueError("Invalid conversation identifier")
    session["updated"] = now()
    target = directory / (identifier + ".json")
    temp = directory / (identifier + "." + uuid.uuid4().hex + ".tmp")
    try:
        with temp.open("w", encoding="utf-8", newline="\n") as out:
            json.dump(session, out, ensure_ascii=False, indent=2)
            out.flush()
            os.fsync(out.fileno())
        os.replace(temp, target)
    finally:
        if temp.exists():
            temp.unlink()


def all_sessions(directory=HISTORY_DIR):
    directory = Path(directory)
    if not directory.exists():
        return [], []
    sessions, errors = [], []
    for path in directory.glob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(data.get("events"), list) or data.get("id") != path.stem:
                raise ValueError("Invalid conversation")
            sessions.append(data)
        except (ValueError, OSError, TypeError) as exc:
            errors.append(f"{path.name}: {exc}")
    return sorted(sessions, key=lambda item: item.get("updated", ""), reverse=True), errors
