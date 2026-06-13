from __future__ import annotations

import json
from pathlib import Path

from .models import User


DEFAULT_DATA_FILE = Path("data/projects.json")


class JsonStorage:
    def __init__(self, path: str | Path = DEFAULT_DATA_FILE):
        self.path = Path(path)

    def load(self) -> list[User]:
        if not self.path.exists():
            return []
        try:
            with self.path.open("r", encoding="utf-8") as file:
                payload = json.load(file)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Could not read invalid JSON from {self.path}.") from exc

        users = payload.get("users", [])
        if not isinstance(users, list):
            raise ValueError("Data file must contain a 'users' list.")
        return [User.from_dict(item) for item in users]

    def save(self, users: list[User]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"users": [user.to_dict() for user in users]}
        with self.path.open("w", encoding="utf-8") as file:
            json.dump(payload, file, indent=2)
            file.write("\n")
