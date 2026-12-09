# standard library imports
from django.contrib import admin

# local project imports
from .models import Task


admin.site.register(Task)
