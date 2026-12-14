# standard library imports
from django.contrib import admin

# local project imports
from .models import List, Task

admin.site.register(List)
admin.site.register(Task)
