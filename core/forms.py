# library imports
from django import forms

# local project imports
from .models import Task, List

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['task']
        labels = { # noqa: RUF012
            "task": ""
        }

        widgets = {  # noqa: RUF012
            "task": forms.TextInput(attrs={
                "placeholder": "Enter a task..."
            })
        }

class ListForm(forms.ModelForm):
    class Meta:
        model = List
        fields = ["title"]

        widgets = {
            "title": forms.TextInput(attrs={
                "placeholder": "Enter list name...",
                "class": "w-full p-3 rounded-lg bg-zinc-950 border border-zinc-700"
            })
        }
