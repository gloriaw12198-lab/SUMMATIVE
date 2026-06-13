# Project Management CLI

A Python command-line project tracker for managing users, projects, and tasks with JSON persistence.

## Features

- Create and list users.
- Assign projects to users.
- Add tasks to projects with contributors.
- Mark tasks complete or reopen them.
- Search projects by title, owner, or description.
- Save data locally in `data/projects.json`.
- Render readable command output with `rich`.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

Run commands from the project root:

```bash
python -m pmanagement add-user --name "Alex" --role admin
python -m pmanagement list-users
python -m pmanagement add-project --user "Alex" --title "CLI Tool"
python -m pmanagement add-task --project "CLI Tool" --title "Implement add-task" --contributors Alex Sam
python -m pmanagement list-projects --user "Alex"
python -m pmanagement list-tasks --project "CLI Tool"
python -m pmanagement complete-task --project "CLI Tool" --task "Implement add-task"
python -m pmanagement search-projects --query cli
```

Use a different data file for testing or demos:

```bash
python -m pmanagement --data-file /tmp/demo-projects.json add-user --name "Riley"
```

## Project Structure

```text
pmanagement/
  cli.py       argparse commands and formatted output
  manager.py   business rules and relationships
  models.py    User, Project, and Task classes
  storage.py   JSON file loading and saving
tests/         pytest coverage for manager and CLI behavior
data/          sample JSON data
```

## Testing

```bash
python -m unittest discover -s tests
```

## Design Notes

The data model uses a one-to-many relationship from `User` to `Project`, and from `Project` to `Task`. Tasks also support multiple contributors by storing contributor names on each task, which models a many-to-many collaboration relationship without requiring a database.
