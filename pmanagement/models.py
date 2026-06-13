from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4


def new_id() -> str:
    return uuid4().hex[:12]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@dataclass
class BaseRecord:
    name: str
    id: str = field(default_factory=new_id)
    created_at: str = field(default_factory=utc_now)

    def rename(self, value: str) -> None:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Name cannot be empty.")
        self.name = cleaned


@dataclass
class Task(BaseRecord):
    contributors: list[str] = field(default_factory=list)
    complete: bool = False
    description: str = ""

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        return cls(
            id=data["id"],
            name=data["name"],
            created_at=data.get("created_at", utc_now()),
            contributors=list(data.get("contributors", [])),
            complete=bool(data.get("complete", False)),
            description=data.get("description", ""),
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "created_at": self.created_at,
            "contributors": self.contributors,
            "complete": self.complete,
            "description": self.description,
        }

    def assign_contributors(self, names: list[str]) -> None:
        for name in names:
            cleaned = name.strip()
            if cleaned and cleaned not in self.contributors:
                self.contributors.append(cleaned)

    def mark_complete(self) -> None:
        self.complete = True

    def reopen(self) -> None:
        self.complete = False


@dataclass
class Project(BaseRecord):
    owner: str = ""
    tasks: list[Task] = field(default_factory=list)
    description: str = ""

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        return cls(
            id=data["id"],
            name=data["name"],
            created_at=data.get("created_at", utc_now()),
            owner=data.get("owner", ""),
            tasks=[Task.from_dict(item) for item in data.get("tasks", [])],
            description=data.get("description", ""),
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "created_at": self.created_at,
            "owner": self.owner,
            "tasks": [task.to_dict() for task in self.tasks],
            "description": self.description,
        }

    def add_task(self, task: Task) -> None:
        if self.find_task(task.name):
            raise ValueError(f"Task '{task.name}' already exists in project '{self.name}'.")
        self.tasks.append(task)

    def find_task(self, title: str) -> Task | None:
        target = title.casefold()
        return next((task for task in self.tasks if task.name.casefold() == target), None)


@dataclass
class User(BaseRecord):
    projects: list[Project] = field(default_factory=list)
    role: str = "developer"

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        return cls(
            id=data["id"],
            name=data["name"],
            created_at=data.get("created_at", utc_now()),
            projects=[Project.from_dict(item) for item in data.get("projects", [])],
            role=data.get("role", "developer"),
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "created_at": self.created_at,
            "role": self.role,
            "projects": [project.to_dict() for project in self.projects],
        }

    def add_project(self, project: Project) -> None:
        if self.find_project(project.name):
            raise ValueError(f"Project '{project.name}' already exists for user '{self.name}'.")
        self.projects.append(project)

    def find_project(self, title: str) -> Project | None:
        target = title.casefold()
        return next((project for project in self.projects if project.name.casefold() == target), None)
