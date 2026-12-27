"""A small, persistent command-line task list."""

import argparse
import json
import os
import stat
import tempfile
from pathlib import Path


def load_tasks(path: Path) -> list[dict]:
    if not path.parent.is_dir():
        raise OSError(f"task directory does not exist: {path.parent}")
    if not path.exists():
        return []
    tasks = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(tasks, list) or any(
        not isinstance(task, dict)
        or type(task.get("id")) is not int
        or not isinstance(task.get("title"), str)
        or type(task.get("done")) is not bool
        for task in tasks
    ):
        raise ValueError("invalid task file format")
    return tasks


def save_tasks(path: Path, tasks: list[dict]) -> None:
    path = path.resolve()
    mode = stat.S_IMODE(path.stat().st_mode) if path.exists() else None
    temporary = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, prefix=f".{path.name}.", delete=False
    )
    temporary_path = Path(temporary.name)
    try:
        with temporary:
            json.dump(tasks, temporary, ensure_ascii=False, indent=2)
            temporary.write("\n")
        if mode is not None:
            os.chmod(temporary_path, mode)
        temporary_path.replace(path)
    finally:
        temporary_path.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="A simple command-line task list")
    parser.add_argument("--file", type=Path, default=Path("tasks.json"), help="task data file")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="show all tasks")
    add = commands.add_parser("add", help="add a task")
    add.add_argument("title", help="task description")
    for name in ("done", "remove"):
        command = commands.add_parser(name, help=f"{name} a task")
        command.add_argument("id", type=int, help="task number")
    args = parser.parse_args()

    try:
        tasks = load_tasks(args.file)
    except (OSError, ValueError) as exc:
        parser.error(f"cannot read tasks: {exc}")

    if args.command == "list":
        if not tasks:
            print("No tasks yet.")
        for task in tasks:
            mark = "x" if task["done"] else " "
            print(f"{task['id']}. [{mark}] {task['title']}")
        return

    if args.command == "add":
        if not args.title.strip():
            parser.error("task description cannot be empty")
        task_id = max((task["id"] for task in tasks), default=0) + 1
        tasks.append({"id": task_id, "title": args.title.strip(), "done": False})
        print(f"Added task {task_id}.")
    else:
        task = next((task for task in tasks if task["id"] == args.id), None)
        if task is None:
            parser.error(f"task {args.id} not found")
        if args.command == "done":
            task["done"] = True
            print(f"Completed task {args.id}.")
        else:
            tasks.remove(task)
            print(f"Removed task {args.id}.")

    try:
        save_tasks(args.file, tasks)
    except OSError as exc:
        parser.error(f"cannot save tasks: {exc}")


if __name__ == "__main__":
    main()
