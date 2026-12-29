# standard library imports
from django.contrib import admin

# local project imports
from .models import List, ListInvitation, ListMembership, Task

admin.site.register(List)
admin.site.register(Task)
admin.site.register(ListInvitation)
admin.site.register(ListMembership)
