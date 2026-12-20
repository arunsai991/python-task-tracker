import argparse
import sqlite3
import sys
from contextlib import contextmanager


DATABASE = "tasks.db"


class TaskNotFoundError(Exception):
    pass


class TaskTracker:
    def __init__(self, database=DATABASE):
        self.database = database
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY,
                    title TEXT NOT NULL,
                    status TEXT NOT NULL CHECK (status IN ('pending', 'done'))
                )
                """
            )

    @contextmanager
    def _connection(self):
        connection = sqlite3.connect(self.database)
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def add(self, title):
        title = title.strip()
        if not title:
            raise ValueError("Task title cannot be empty.")

        with self._connection() as connection:
            cursor = connection.execute(
                "INSERT INTO tasks (title, status) VALUES (?, ?)",
                (title, "pending"),
            )
            return cursor.lastrowid

    def list(self, status=None):
        if status not in (None, "pending", "done"):
            raise ValueError("Status must be 'pending' or 'done'.")

        with self._connection() as connection:
            if status is None:
                cursor = connection.execute(
                    "SELECT id, title, status FROM tasks ORDER BY id"
                )
            else:
                cursor = connection.execute(
                    "SELECT id, title, status FROM tasks WHERE status = ? ORDER BY id",
                    (status,),
                )
            return cursor.fetchall()

    def done(self, task_id):
        with self._connection() as connection:
            cursor = connection.execute(
                "UPDATE tasks SET status = ? WHERE id = ?",
                ("done", task_id),
            )
            if cursor.rowcount == 0:
                raise TaskNotFoundError("Task {} was not found.".format(task_id))

    def delete(self, task_id):
        with self._connection() as connection:
            cursor = connection.execute(
                "DELETE FROM tasks WHERE id = ?",
                (task_id,),
            )
            if cursor.rowcount == 0:
                raise TaskNotFoundError("Task {} was not found.".format(task_id))


def build_parser():
    parser = argparse.ArgumentParser(description="Manage a local task list.")
    commands = parser.add_subparsers(dest="command", required=True)

    add_command = commands.add_parser("add", help="Add a task")
    add_command.add_argument("title", help="Task title")

    list_command = commands.add_parser("list", help="List tasks")
    list_command.add_argument(
        "--status",
        choices=("pending", "done"),
        help="Show only tasks with this status",
    )

    done_command = commands.add_parser("done", help="Mark a task as done")
    done_command.add_argument("id", type=int, help="Task ID")

    delete_command = commands.add_parser("delete", help="Delete a task")
    delete_command.add_argument("id", type=int, help="Task ID")

    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    tracker = TaskTracker()

    try:
        if args.command == "add":
            task_id = tracker.add(args.title)
            print("Added task {}: {}".format(task_id, args.title.strip()))
        elif args.command == "list":
            tasks = tracker.list(args.status)
            if not tasks:
                print("No tasks found.")
            for task_id, title, status in tasks:
                print("{}. [{}] {}".format(task_id, status, title))
        elif args.command == "done":
            tracker.done(args.id)
            print("Marked task {} as done.".format(args.id))
        elif args.command == "delete":
            tracker.delete(args.id)
            print("Deleted task {}.".format(args.id))
    except (TaskNotFoundError, ValueError) as error:
        print("Error: {}".format(error), file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
