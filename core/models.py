from tabnanny import verbose

from django.conf import settings
from django.db import models


class List(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="users_lists"
    )

    title = models.CharField(max_length=200)

    def __str__(self):
        return self.title


class BaseTaskItem(models.Model):
    task = models.CharField(max_length=200)
    is_complete = models.BooleanField(default=False, verbose_name="Is Complete")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

    def __str__(self):
        return self.task


class Task(BaseTaskItem):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tasks",
    )
    list = models.ForeignKey(
        List,
        on_delete=models.CASCADE,
        related_name="tasks",
    )


class SubTask(BaseTaskItem):
    parent = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name="subtasks",
    )
