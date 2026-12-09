# standard library imports
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST


# local project imports
from .models import Task
from .forms import TaskForm


def index(request):
    tasks =  Task.objects.filter(isComplete=False) # return only uncompleted tasks
    form = TaskForm()

    # handle form submission
    if(request.method == "POST"):
        # 1)  Bind submitted data
        form = TaskForm(request.POST)

        #2) Run validation rules
        if form.is_valid():
            # 3) Access sanitized data via form.cleaned_data (or form.save() for ModelForms)
            form.save()

            # 4) Always redirect after a successful POST to prevent duplicate submissions
            return redirect("index")
        else:
            # 5) Instantiate a blank form for a GET request
            form = TaskForm()

    context = {
        'tasks': tasks,
        'form': form,
    }
    return render(request, 'core/index.html', context)

@require_POST
def mark_completed(request, task_id):
    task = get_object_or_404(Task, pk=task_id)
    task.isComplete = True
    task.save()

    return redirect("index")


@require_POST
def delete_task(request, task_id):
    task = get_object_or_404(Task, pk=task_id)
    task.delete()

    return redirect("index")
