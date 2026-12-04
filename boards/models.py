from django.db import models

from django.conf import settings


class Board(models.Model):
    """Represent a Kanban board."""

    title = models.CharField(max_length=200)
    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name="participating_boards"
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="owned_boards", on_delete=models.CASCADE
    )

    def __str__(self):
        return self.title


class Task(models.Model):
    """Represent a task on a board."""

    title = models.CharField(max_length=200)
    description = models.TextField()

    class TaskStatus(models.TextChoices):
        TODO = "to-do"
        PROGRESS = "in-progress"
        REVIEW = "review"
        DONE = "done"

    status = models.CharField(choices=TaskStatus, max_length=11)

    class TaskPriority(models.TextChoices):
        LOW = "low"
        MEDIUM = "medium"
        HIGH = "high"

    priority = models.CharField(choices=TaskPriority, max_length=6)

    due_date = models.DateField()
    assignee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="assigned_tasks",
        blank=True,
        null=True,
    )
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="review_tasks",
        blank=True,
        null=True,
    )
    board = models.ForeignKey(Board, on_delete=models.CASCADE, related_name="tasks")
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tasks"
    )

    def __str__(self):
        return self.title


class Comment(models.Model):
    """Represent a comment on a task."""

    created_at = models.DateTimeField(auto_now_add=True)
    content = models.TextField()
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
    )
    task = models.ForeignKey(Task, on_delete=models.CASCADE)

    def __str__(self):
        return self.content
