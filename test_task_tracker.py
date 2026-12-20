import contextlib
import io
import os
import tempfile
import unittest

from task_tracker import TaskNotFoundError, TaskTracker, main


class TaskTrackerTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database = os.path.join(self.temporary_directory.name, "test.db")
        self.tracker = TaskTracker(self.database)

    def tearDown(self):
        self.temporary_directory.cleanup()

    def test_add_and_filter_tasks(self):
        first_id = self.tracker.add("  Buy milk  ")
        self.tracker.add("Write tests")
        self.tracker.done(first_id)

        self.assertEqual(
            self.tracker.list(),
            [
                (first_id, "Buy milk", "done"),
                (first_id + 1, "Write tests", "pending"),
            ],
        )
        self.assertEqual(
            self.tracker.list("pending"),
            [(first_id + 1, "Write tests", "pending")],
        )
        self.assertEqual(
            self.tracker.list("done"),
            [(first_id, "Buy milk", "done")],
        )

    def test_delete_task(self):
        task_id = self.tracker.add("Temporary task")

        self.tracker.delete(task_id)

        self.assertEqual(self.tracker.list(), [])

    def test_missing_ids_raise_clear_error(self):
        for operation in (self.tracker.done, self.tracker.delete):
            with self.subTest(operation=operation.__name__):
                with self.assertRaisesRegex(TaskNotFoundError, "Task 99 was not found"):
                    operation(99)

    def test_rejects_empty_titles_and_invalid_status(self):
        with self.assertRaisesRegex(ValueError, "title cannot be empty"):
            self.tracker.add("   ")
        with self.assertRaisesRegex(ValueError, "Status must be"):
            self.tracker.list("unknown")

    def test_cli_uses_local_tasks_database_and_reports_errors(self):
        output = io.StringIO()
        original_directory = os.getcwd()
        try:
            os.chdir(self.temporary_directory.name)
            with contextlib.redirect_stdout(output):
                self.assertEqual(main(["add", "CLI task"]), 0)
            self.assertIn("Added task 1: CLI task", output.getvalue())

            output = io.StringIO()
            with contextlib.redirect_stderr(output):
                self.assertEqual(main(["delete", "99"]), 1)
            self.assertIn("Task 99 was not found.", output.getvalue())
            self.assertTrue(
                os.path.isfile(
                    os.path.join(self.temporary_directory.name, "tasks.db")
                )
            )
        finally:
            os.chdir(original_directory)

    def test_cli_reports_invalid_input(self):
        output = io.StringIO()
        with contextlib.redirect_stderr(output):
            self.assertEqual(main(["add", "   "]), 1)
        self.assertIn("Task title cannot be empty.", output.getvalue())

        output = io.StringIO()
        with contextlib.redirect_stderr(output):
            with self.assertRaises(SystemExit) as error:
                main(["done", "not-an-id"])
        self.assertEqual(error.exception.code, 2)
        self.assertIn("invalid int value", output.getvalue())


if __name__ == "__main__":
    unittest.main()
