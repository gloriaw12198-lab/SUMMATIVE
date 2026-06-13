import json
import unittest

from pmanagement.manager import ProjectManager
from pmanagement.storage import JsonStorage


class ProjectManagerTests(unittest.TestCase):
    def make_manager(self, tmp_path):
        return ProjectManager(JsonStorage(tmp_path / "projects.json"))

    def test_add_user_project_and_task_persist(self):
        with self.subTest():
            from tempfile import TemporaryDirectory
            from pathlib import Path

            with TemporaryDirectory() as directory:
                tmp_path = Path(directory)
                manager = self.make_manager(tmp_path)

                manager.add_user("Alex", "admin")
                manager.add_project("Alex", "CLI Tool", "Course project")
                task = manager.add_task("CLI Tool", "Implement add-task", ["Alex", "Sam"])

                self.assertEqual(task.contributors, ["Alex", "Sam"])

                reloaded = self.make_manager(tmp_path)
                user = reloaded.require_user("Alex")
                self.assertEqual(user.role, "admin")
                self.assertEqual(user.projects[0].name, "CLI Tool")
                self.assertEqual(user.projects[0].tasks[0].name, "Implement add-task")

    def test_duplicate_user_raises(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path

        with TemporaryDirectory() as directory:
            manager = self.make_manager(Path(directory))
            manager.add_user("Alex")

            with self.assertRaisesRegex(ValueError, "already exists"):
                manager.add_user("alex")

    def test_complete_and_reopen_task(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path

        with TemporaryDirectory() as directory:
            manager = self.make_manager(Path(directory))
            manager.add_user("Alex")
            manager.add_project("Alex", "CLI Tool")
            manager.add_task("CLI Tool", "Write tests")

            self.assertTrue(manager.update_task_status("CLI Tool", "Write tests", True).complete)
            self.assertFalse(manager.update_task_status("CLI Tool", "Write tests", False).complete)

    def test_search_projects(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path

        with TemporaryDirectory() as directory:
            manager = self.make_manager(Path(directory))
            manager.add_user("Alex")
            manager.add_project("Alex", "CLI Tool", "Python argparse tracker")
            manager.add_project("Alex", "Website")

            matches = manager.search_projects("argparse")

            self.assertEqual([project.name for project in matches], ["CLI Tool"])

    def test_storage_writes_valid_json(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path

        with TemporaryDirectory() as directory:
            tmp_path = Path(directory)
            manager = self.make_manager(tmp_path)
            manager.add_user("Alex")

            payload = json.loads((tmp_path / "projects.json").read_text(encoding="utf-8"))

            self.assertEqual(payload["users"][0]["name"], "Alex")


if __name__ == "__main__":
    unittest.main()
