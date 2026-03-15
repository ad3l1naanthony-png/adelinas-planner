import argparse
from task_manager import TaskManager


def main():
    parser = argparse.ArgumentParser(description="CLI Task Manager")
    subparsers = parser.add_subparsers(dest="command")

    # add
    add_parser = subparsers.add_parser("add", help="Добави задача")
    add_parser.add_argument("title", type=str, help="Заглавие на задачата")

    # list
    subparsers.add_parser("list", help="Покажи всички задачи")

    # done
    done_parser = subparsers.add_parser("done", help="Маркирай задача като завършена")
    done_parser.add_argument("id", type=int, help="Номер на задачата")

    # delete
    delete_parser = subparsers.add_parser("delete", help="Изтрий задача")
    delete_parser.add_argument("id", type=int, help="Номер на задачата")

    args = parser.parse_args()
    try:
        tm = TaskManager()
    except Exception as e:
        print(f"Грешка при зареждане: {e}")
        return

    if args.command == "add":
        tm.add_task(args.title)
    elif args.command == "list":
        tm.list_tasks()
    elif args.command == "done":
        tm.complete_task(args.id)
    elif args.command == "delete":
        tm.delete_task(args.id)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()