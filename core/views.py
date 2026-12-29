from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .forms import ListForm, TaskForm
from .models import List, ListInvitation, ListMembership, Task


# Shared authorization helper
def get_accessible_lists(user):
    """
    Returns Lists user currently owns AND Lists
    where user has a corresponding ListMembership record
    """
    return List.objects.filter(Q(user=user) | Q(memberships__user=user)).distinct()


def get_task_action_list(request):
    """
    ensures a user cannot bypass authorization by manipulating the hidden form input.
    """
    try:
        list_id = int(request.POST.get("list_id"))
    except (TypeError, ValueError):
        raise Http404("Invalid list ID")

    return get_object_or_404(
        get_accessible_lists(request.user),
        pk=list_id,
    )


@login_required
def index(request):
    lists = get_accessible_lists(request.user)

    list_id = request.GET.get("list")

    # Select requested list or default to first accessible list
    if list_id is not None:
        try:
            list_id = int(list_id)
        except ValueError:
            raise Http404("Invalid list ID")

        selected_list = get_object_or_404(lists, pk=list_id)
    else:
        selected_list = lists.order_by("id").first()

    # Retrieve tasks
    if selected_list is not None:
        tasks = selected_list.tasks.filter(is_complete=False)
    else:
        tasks = Task.objects.none()

    # Initialize task form
    form = TaskForm(request.POST if request.method == "POST" else None)

    # Restrict parent task choices if exposed by TaskForm
    if "parent" in form.fields:
        form.fields["parent"].queryset = (
            Task.objects.filter(list=selected_list)
            if selected_list is not None
            else Task.objects.none()
        )

    # Handle task creation
    if request.method == "POST":
        if selected_list is None:
            raise Http404("No list selected")

        if form.is_valid():
            task = form.save(commit=False)
            task.list = selected_list
            task.user = request.user
            task.save()

            return redirect(reverse("index", query={"list": selected_list.id}))

    context = {
        "tasks": tasks,
        "form": form,
        "lists": lists,
        "selected_list": selected_list,
        "list_form": ListForm(),
    }

    return render(request, "core/index.html", context)


@login_required
@require_POST
def mark_completed(request, task_id):
    selected_list = get_task_action_list(request)
    # An empty queryset can be deleted without raising a DoesNotExist exception.
    # (a user could attempt to complete a task that another user just deleted.)
    Task.objects.filter(
        pk=task_id,
        list=selected_list,
        is_complete=False,
    ).update(
        is_complete=True,
        updated_at=timezone.now(),
    )

    return redirect(reverse("index", query={"list": selected_list.id}))


@login_required
@require_POST
def delete_task(request, task_id):
    selected_list = get_task_action_list(request)

    # An empty queryset can be deleted without raising a DoesNotExist exception.
    # (prevents error if two users try to delete same Task)
    Task.objects.filter(
        pk=task_id,
        list=selected_list,
    ).delete()

    return redirect(reverse("index", query={"list": selected_list.id}))


@login_required
@require_POST
def create_list(request):
    form = ListForm(request.POST)

    if form.is_valid():
        new_list = form.save(commit=False)
        new_list.user = request.user
        new_list.save()

        return redirect(reverse("index", query={"list": new_list.id}))

    return redirect("index")


@login_required
@require_GET
@never_cache
def share_list(request, list_id):
    selected_list = get_object_or_404(
        List,
        pk=list_id,
        user=request.user,  # Notice that we're not using get_accessible_lists() here, only the owner should be able to generate or retrieve invitation links. A collaborator shouldn't automatically have permission to invite additional people.
    )
    invitation = (
        selected_list.invitations.filter(
            is_revoked=False,
            used_at__isnull=True,
            expires_at__gt=timezone.now(),
        )
        .order_by("-created_at")
        .first()
    )

    invite_url = None

    if invitation is not None:
        invite_url = request.build_absolute_uri(
            reverse(
                "accept_invitation",
                kwargs={"token": invitation.token},
            )
        )

    context = {
        "selected_list": selected_list,
        "invitation": invitation,
        "invite_url": invite_url,
    }

    return render(request, "core/share_list.html", context)


@login_required
@require_POST
def create_invitation(request, list_id):
    selected_list = get_object_or_404(
        List,
        pk=list_id,
        user=request.user,
    )

    ListInvitation.objects.create(list=selected_list)

    return redirect(
        "share_list",
        list_id=selected_list.id,
    )


@login_required
@require_http_methods(["GET", "POST"])
@never_cache
def accept_invitation(request, token):
    invitation = get_object_or_404(
        ListInvitation.objects.select_related("list"),
        token=token,
    )

    if not invitation.is_valid:
        return render(
            request,
            "core/invalid_invitation.html",
            status=404,
        )

    selected_list = invitation.list

    # Owner or existing collaborator
    if (
        selected_list.user_id == request.user.id
        or ListMembership.objects.filter(
            user=request.user,
            list=selected_list,
        ).exists()
    ):
        return redirect(reverse("index", query={"list": selected_list.id}))

    if request.method == "POST":
        with transaction.atomic():
            now = timezone.now()

            claimed = ListInvitation.objects.filter(
                pk=invitation.pk,
                is_revoked=False,
                used_at__isnull=True,
                expires_at__gt=now,
            ).update(
                used_at=now,
                used_by=request.user,
            )

            if claimed != 1:
                return render(
                    request,
                    "core/invalid_invitation.html",
                    status=404,
                )

            ListMembership.objects.get_or_create(
                user=request.user,
                list=selected_list,
            )

        return redirect(reverse("index", query={"list": selected_list.id}))

    context = {
        "invitation": invitation,
        "selected_list": selected_list,
    }

    return render(
        request,
        "core/accept_invitation.html",
        context,
    )
