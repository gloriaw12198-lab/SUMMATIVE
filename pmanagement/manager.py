from __future__ import annotations

from .models import Project, Task, User
from .storage import JsonStorage


class ProjectManager:
    def __init__(self, storage: JsonStorage):
        self.storage = storage
        self.users = storage.load()

    def save(self) -> None:
        self.storage.save(self.users)

    def add_user(self, name: str, role: str = "developer") -> User:
        cleaned = self._required(name, "User name")
        if self.find_user(cleaned):
            raise ValueError(f"User '{cleaned}' already exists.")
        user = User(name=cleaned, role=role.strip() or "developer")
        self.users.append(user)
        self.save()
        return user

    def list_users(self) -> list[User]:
        return sorted(self.users, key=lambda user: user.name.casefold())

    def find_user(self, name: str) -> User | None:
        target = name.casefold()
        return next((user for user in self.users if user.name.casefold() == target), None)

    def require_user(self, name: str) -> User:
        user = self.find_user(name)
        if user is None:
            raise ValueError(f"User '{name}' was not found.")
        return user

    def add_project(self, user_name: str, title: str, description: str = "") -> Project:
        user = self.require_user(user_name)
        cleaned = self._required(title, "Project title")
        if self.find_project(cleaned):
            raise ValueError(f"Project '{cleaned}' already exists.")
        project = Project(name=cleaned, owner=user.name, description=description)
        user.add_project(project)
        self.save()
        return project

    def list_projects(self, user_name: str | None = None) -> list[Project]:
        if user_name:
            return sorted(self.require_user(user_name).projects, key=lambda project: project.name.casefold())
        projects = [project for user in self.users for project in user.projects]
        return sorted(projects, key=lambda project: (project.owner.casefold(), project.name.casefold()))

    def find_project(self, title: str) -> Project | None:
        target = title.casefold()
        for user in self.users:
            for project in user.projects:
                if project.name.casefold() == target:
                    return project
        return None

    def require_project(self, title: str) -> Project:
        project = self.find_project(title)
        if project is None:
            raise ValueError(f"Project '{title}' was not found.")
        return project

    def add_task(
        self,
        project_title: str,
        title: str,
        contributors: list[str] | None = None,
        description: str = "",
    ) -> Task:
        project = self.require_project(project_title)
        cleaned = self._required(title, "Task title")
        task = Task(name=cleaned, description=description)
        task.assign_contributors(contributors or [])
        project.add_task(task)
        self.save()
        return task

    def list_tasks(self, project_title: str) -> list[Task]:
        project = self.require_project(project_title)
        return sorted(project.tasks, key=lambda task: (task.complete, task.name.casefold()))

    def update_task_status(self, project_title: str, task_title: str, complete: bool) -> Task:
        project = self.require_project(project_title)
        task = project.find_task(task_title)
        if task is None:
            raise ValueError(f"Task '{task_title}' was not found in project '{project.name}'.")
        if complete:
            task.mark_complete()
        else:
            task.reopen()
        self.save()
        return task

    def search_projects(self, query: str) -> list[Project]:
        target = self._required(query, "Search query").casefold()
        matches = []
        for project in self.list_projects():
            haystack = " ".join([project.name, project.owner, project.description]).casefold()
            if target in haystack:
                matches.append(project)
        return matches

    @staticmethod
    def _required(value: str, label: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError(f"{label} cannot be empty.")
        return cleaned
