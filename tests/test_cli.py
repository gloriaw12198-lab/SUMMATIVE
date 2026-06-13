import contextlib
import io
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pmanagement.cli import main


class CliTests(unittest.TestCase):
    def test_cli_flow_uses_data_file(self):
        with TemporaryDirectory() as directory:
            data_file = Path(directory) / "cli-data.json"
            output = io.StringIO()

            with contextlib.redirect_stdout(output):
                self.assertEqual(main(["--data-file", str(data_file), "add-user", "--name", "Alex"]), 0)
                self.assertEqual(
                    main(["--data-file", str(data_file), "add-project", "--user", "Alex", "--title", "CLI Tool"]),
                    0,
                )
                self.assertEqual(
                    main(
                        [
                            "--data-file",
                            str(data_file),
                            "add-task",
                            "--project",
                            "CLI Tool",
                            "--title",
                            "Implement add-task",
                            "--contributors",
                            "Alex",
                        ]
                    ),
                    0,
                )
                self.assertEqual(main(["--data-file", str(data_file), "list-tasks", "--project", "CLI Tool"]), 0)

            self.assertIn("Implement add-task", output.getvalue())

    def test_cli_returns_error_for_missing_user(self):
        with TemporaryDirectory() as directory:
            data_file = Path(directory) / "cli-data.json"
            output = io.StringIO()

            with contextlib.redirect_stdout(output):
                result = main(
                    [
                        "--data-file",
                        str(data_file),
                        "add-project",
                        "--user",
                        "Missing",
                        "--title",
                        "Nope",
                    ]
                )

            self.assertEqual(result, 1)
            self.assertIn("was not found", output.getvalue())


if __name__ == "__main__":
    unittest.main()
