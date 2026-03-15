from datetime import datetime


class Task:

    def __init__(self, task_id: int, title: str, priority: str = "medium",
                 category: str = "general", deadline: str = None):
        self.id = task_id
        self.title = title
        self.done = False
        self.created_at = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.priority = priority      # "high", "medium", "low"
        self.category = category      # "work", "personal", "study", "general"
        self.deadline = deadline      # "2026-03-20" или None

    def mark_done(self):
        self.done = True

    def is_overdue(self):
        if self.deadline and not self.done:
            deadline_dt = datetime.strptime(self.deadline, "%Y-%m-%d")
            return datetime.now() > deadline_dt
        return False

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "done": self.done,
            "created_at": self.created_at,
            "priority": self.priority,
            "category": self.category,
            "deadline": self.deadline
        }

    @classmethod
    def from_dict(cls, data: dict):
        task = cls(
            data["id"],
            data["title"],
            data.get("priority", "medium"),
            data.get("category", "general"),
            data.get("deadline", None)
        )
        task.done = data["done"]
        task.created_at = data["created_at"]
        return task

    def __str__(self) -> str:
        status = "✓" if self.done else "○"
        return f"[{status}] #{self.id} - {self.title} ({self.created_at})"