# Python Task Tracker

A beginner-friendly command-line task tracker built with Python 3's standard
library and SQLite. It stores tasks in a local `tasks.db` file in the current
directory.

## Setup

Install Python 3. Run the program from this directory; no packages or setup
steps are required:

```sh
python3 task_tracker.py --help
```

## Commands

```sh
python3 task_tracker.py add "Read a book"
python3 task_tracker.py list
python3 task_tracker.py list --status pending
python3 task_tracker.py done 1
python3 task_tracker.py delete 1
```

New tasks start with `pending` status. Use `done ID` to mark a task complete.
The list command shows each task's ID, status, and title. IDs are assigned by
SQLite and are shown in the list output. Missing IDs and empty titles produce
clear error messages.

Run the tests with:

```sh
python3 -m unittest
```

## Limitations

The database is local to the directory where the commands are run. This small
learning project has no due dates, priorities, editing, synchronization, or
multi-user support.

This is an AI-assisted learning project.
