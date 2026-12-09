# library imports
from django import forms

# local project imports
from .models import Task

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title']
        labels = { # noqa: RUF012
            "title": ""
        }

        widgets = {  # noqa: RUF012
            "title": forms.TextInput(attrs={
                "placeholder": "Enter a task..."
            })
        }
