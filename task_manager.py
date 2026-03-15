import json
from task import Task


class TaskManager:

    def __init__(self, filepath: str = "tasks.json"):
        self.filepath = filepath
        self.tasks = []
        self.load()

    def load(self):
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.tasks = [Task.from_dict(t) for t in data]
        except FileNotFoundError:
            self.tasks = []
            self.save()
        except json.JSONDecodeError:
            print("Грешка: tasks.json е повреден. Започвам с празен списък.")
            self.tasks = []
            self.save()

    def save(self):
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump([t.to_dict() for t in self.tasks], f, indent=2, ensure_ascii=False)

    def add_task(self, title: str):
        new_id = max((t.id for t in self.tasks), default=0) + 1
        task = Task(new_id, title)
        self.tasks.append(task)
        self.save()
        print(f"Добавена задача: {task}")

    def list_tasks(self):
        if not self.tasks:
            print("Няма задачи.")
            return
        for task in self.tasks:
            print(task)

    def complete_task(self, task_id: int):
        for task in self.tasks:
            if task.id == task_id:
                task.mark_done()
                self.save()
                print(f"Завършена: {task}")
                return
        print(f"Няма задача с номер {task_id}.")

    def delete_task(self, task_id: int):
        for task in self.tasks:
            if task.id == task_id:
                self.tasks.remove(task)
                self.save()
                print(f"Изтрита задача #{task_id}.")
                return
        print(f"Няма задача с номер {task_id}.")