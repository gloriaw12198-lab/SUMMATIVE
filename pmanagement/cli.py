from __future__ import annotations

import argparse
import re
from pathlib import Path

try:
    from rich.console import Console
    from rich.table import Table
except ModuleNotFoundError:
    Console = None
    Table = None

from .manager import ProjectManager
from .storage import DEFAULT_DATA_FILE, JsonStorage


class PlainConsole:
    def print(self, value) -> None:
        print(re.sub(r"\[/?[a-zA-Z]+\]", "", str(value)))


class PlainTable:
    def __init__(self, title: str):
        self.title = title
        self.columns: list[str] = []
        self.rows: list[list[str]] = []

    def add_column(self, name: str, **_kwargs) -> None:
        self.columns.append(name)

    def add_row(self, *values: str) -> None:
        self.rows.append([str(value) for value in values])

    def __str__(self) -> str:
        lines = [self.title, " | ".join(self.columns)]
        lines.extend(" | ".join(row) for row in self.rows)
        return "\n".join(lines)


console = Console() if Console else PlainConsole()
Table = Table or PlainTable


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pmanagement",
        description="Manage users, projects, and tasks from the command line.",
    )
    parser.add_argument(
        "--data-file",
        default=str(DEFAULT_DATA_FILE),
        help="Path to the JSON data file. Defaults to data/projects.json.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_user = subparsers.add_parser("add-user", help="Create a user.")
    add_user.add_argument("--name", required=True)
    add_user.add_argument("--role", default="developer")
    add_user.set_defaults(handler=handle_add_user)

    list_users = subparsers.add_parser("list-users", help="List users.")
    list_users.set_defaults(handler=handle_list_users)

    add_project = subparsers.add_parser("add-project", help="Create a project for a user.")
    add_project.add_argument("--user", required=True)
    add_project.add_argument("--title", required=True)
    add_project.add_argument("--description", default="")
    add_project.set_defaults(handler=handle_add_project)

    list_projects = subparsers.add_parser("list-projects", help="List projects.")
    list_projects.add_argument("--user", help="Only show projects for this user.")
    list_projects.set_defaults(handler=handle_list_projects)

    search_projects = subparsers.add_parser("search-projects", help="Search projects by title, owner, or description.")
    search_projects.add_argument("--query", required=True)
    search_projects.set_defaults(handler=handle_search_projects)

    add_task = subparsers.add_parser("add-task", help="Create a task in a project.")
    add_task.add_argument("--project", required=True)
    add_task.add_argument("--title", required=True)
    add_task.add_argument("--contributors", nargs="*", default=[])
    add_task.add_argument("--description", default="")
    add_task.set_defaults(handler=handle_add_task)

    list_tasks = subparsers.add_parser("list-tasks", help="List tasks for a project.")
    list_tasks.add_argument("--project", required=True)
    list_tasks.set_defaults(handler=handle_list_tasks)

    complete_task = subparsers.add_parser("complete-task", help="Mark a task as complete.")
    complete_task.add_argument("--project", required=True)
    complete_task.add_argument("--task", required=True)
    complete_task.set_defaults(handler=handle_complete_task)

    reopen_task = subparsers.add_parser("reopen-task", help="Mark a completed task as open.")
    reopen_task.add_argument("--project", required=True)
    reopen_task.add_argument("--task", required=True)
    reopen_task.set_defaults(handler=handle_reopen_task)

    return parser


def make_manager(args: argparse.Namespace) -> ProjectManager:
    return ProjectManager(JsonStorage(Path(args.data_file)))


def handle_add_user(args: argparse.Namespace) -> None:
    user = make_manager(args).add_user(args.name, args.role)
    console.print(f"[green]Created user[/green] {user.name} ({user.role})")


def handle_list_users(args: argparse.Namespace) -> None:
    users = make_manager(args).list_users()
    table = Table(title="Users")
    table.add_column("Name")
    table.add_column("Role")
    table.add_column("Projects", justify="right")
    for user in users:
        table.add_row(user.name, user.role, str(len(user.projects)))
    console.print(table if users else "No users found.")


def handle_add_project(args: argparse.Namespace) -> None:
    project = make_manager(args).add_project(args.user, args.title, args.description)
    console.print(f"[green]Created project[/green] {project.name} for {project.owner}")


def handle_list_projects(args: argparse.Namespace) -> None:
    projects = make_manager(args).list_projects(args.user)
    render_projects(projects)


def handle_search_projects(args: argparse.Namespace) -> None:
    projects = make_manager(args).search_projects(args.query)
    render_projects(projects)


def handle_add_task(args: argparse.Namespace) -> None:
    task = make_manager(args).add_task(args.project, args.title, args.contributors, args.description)
    console.print(f"[green]Created task[/green] {task.name}")


def handle_list_tasks(args: argparse.Namespace) -> None:
    tasks = make_manager(args).list_tasks(args.project)
    table = Table(title=f"Tasks: {args.project}")
    table.add_column("Status")
    table.add_column("Title")
    table.add_column("Contributors")
    for task in tasks:
        status = "done" if task.complete else "open"
        table.add_row(status, task.name, ", ".join(task.contributors) or "-")
    console.print(table if tasks else "No tasks found.")


def handle_complete_task(args: argparse.Namespace) -> None:
    task = make_manager(args).update_task_status(args.project, args.task, complete=True)
    console.print(f"[green]Completed task[/green] {task.name}")


def handle_reopen_task(args: argparse.Namespace) -> None:
    task = make_manager(args).update_task_status(args.project, args.task, complete=False)
    console.print(f"[yellow]Reopened task[/yellow] {task.name}")


def render_projects(projects) -> None:
    table = Table(title="Projects")
    table.add_column("Owner")
    table.add_column("Title")
    table.add_column("Tasks", justify="right")
    table.add_column("Complete", justify="right")
    for project in projects:
        complete_count = sum(task.complete for task in project.tasks)
        table.add_row(project.owner, project.name, str(len(project.tasks)), str(complete_count))
    console.print(table if projects else "No projects found.")


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        args.handler(args)
    except ValueError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
