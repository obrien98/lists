from tabnanny import verbose

from django.db import models

class Task(models.Model):
    title =  models.CharField(max_length=200)
    isComplete = models.BooleanField(default=False, verbose_name="Is Complete")
    created_at = models.DateTimeField(auto_now_add=True)  # Set once on creation
    updated_at = models.DateTimeField(auto_now=True)      # Updated on every .save()

    def __str__(self):
        return self.title
