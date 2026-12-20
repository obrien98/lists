# standard library imports
from django.shortcuts import render, redirect, get_object_or_404, reverse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required


# local project imports
from .models import Task, List
from .forms import TaskForm, ListForm

@login_required
def index(request):
    list_id = request.GET.get("list", 1)

    selected_list = get_object_or_404(List, pk=list_id)
    lists = List.objects.filter(user=request.user)

    tasks = selected_list.tasks.filter(isComplete=False)

    form = TaskForm()

    # handle form submission
    if(request.method == "POST"):
        # 1)  Bind submitted data
        form = TaskForm(request.POST)

        #2) Run validation rules
        if form.is_valid():
            # 3) Access sanitized data via form.cleaned_data (or form.save() for ModelForms)
            task = form.save(commit=False)
            task.list = selected_list
            task.user = request.user
            task.save()

            # 4) Always redirect after a successful POST to prevent duplicate submissions
            return redirect(f"/?list={selected_list.id}")
        else:
            # 5) Instantiate a blank form for a GET request
            form = TaskForm()

    context = {
        "tasks": tasks,
        "form": form,
        "lists": lists,
        "selected_list": selected_list,
        "list_form": ListForm(),

    }
    return render(request, 'core/index.html', context)

@login_required
@require_POST
def mark_completed(request, task_id):
    task = get_object_or_404(Task, pk=task_id)
    task.isComplete = True
    task.save()

    return redirect(
        reverse("index", query={"list":task.list_id})
    )


@login_required
@require_POST
def delete_task(request, task_id):
    task = get_object_or_404(Task, pk=task_id)

    list_id = task.list_id
    task.delete()

    return redirect(
        reverse("index", query={"list":list_id})
    )


@login_required
@require_POST
def create_list(request):
    form = ListForm(request.POST)

    if form.is_valid():
        new_list = form.save(commit=False)
        new_list.user = request.user
        new_list.save()

        return redirect(
            reverse("index", query={"list": new_list.id})
        )

    return redirect("index")
