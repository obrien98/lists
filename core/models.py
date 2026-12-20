from tabnanny import verbose

from django.db import models
from django.conf import settings


class List(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="users_lists"
    )

    title =  models.CharField(max_length=200)

    def __str__(self):
        return self.title

class Task(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="users_tasks"
    )
    list = models.ForeignKey(
        List,
        on_delete=models.CASCADE,
        related_name="tasks"  # Optional: customizes reverse lookup
    )

    task =  models.CharField(max_length=200)
    isComplete = models.BooleanField(default=False, verbose_name="Is Complete")
    created_at = models.DateTimeField(auto_now_add=True)  # Set once on creation
    updated_at = models.DateTimeField(auto_now=True)      # Updated on every .save()

    def __str__(self):
        return self.task
