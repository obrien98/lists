# standard library imports
from django.urls import path

# local project imports
from . import views as core_views

urlpatterns = [
    path("", core_views.index, name="index"),
    path("complete/<int:task_id>/", core_views.mark_completed, name="mark_completed"),
    path("delete/<int:task_id>/", core_views.delete_task, name="delete_task"),
    path("lists/create/", core_views.create_list, name="create_list"),
    path(
        "lists/<int:list_id>/share/",
        core_views.share_list,
        name="share_list",
    ),
    path(
        "lists/<int:list_id>/invite/",
        core_views.create_invitation,
        name="create_invitation",
    ),
    path(
        "invite/<uuid:token>/",
        core_views.accept_invitation,
        name="accept_invitation",
    ),
]
