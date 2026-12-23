from django.shortcuts import render, redirect
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.http import HttpResponseBadRequest
from django.contrib.auth.decorators import login_required

from .models import Food, LogEntry
from .forms import FoodForm, LogEntryForm, QuickEntryForm


# @login_required
# def dashboard_view(request):
#     # Only fetch items belonging to the currently logged-in user
#     user_logs = FoodLog.objects.filter(user=request.user)
#     return render(request, "dashboard.html", {"logs": user_logs})


@login_required
def index(request):

    # get LogEntry data
    today = timezone.localdate()
    daily_log = LogEntry.objects.filter(user=request.user).filter(created_at__date=today).select_related("food")
        # With select_related() You're explicitly telling Django:
        # I'm going to need the associated Food objects too. Retrieve them at the same time.
        #Django accomplishes this using a SQL JOIN.
    total_calories = sum(
        entry.get_total_calories for entry in daily_log
    )


    context = {
        'daily_log_entry_objs' : daily_log,
        'total_calories' : total_calories,
        'food_form' : FoodForm(),
        "log_entry_form": LogEntryForm(user=request.user),
        "quick_entry_form": QuickEntryForm()
    }
    return render(request, 'calorie_counter/index.html', context)

@login_required
@require_POST
def add_food(request):
    form = FoodForm(request.POST)

    if form.is_valid():
        food = form.save(commit=False)
        food.user = request.user
        food.save()

        if request.POST.get("return_to") == "manage_food_db":
            return redirect("manage_food_db")
        return redirect("food_log_home")

    return HttpResponseBadRequest(form.errors.as_text())

@login_required
@require_POST
def add_log_entry(request):
    if(request.method == "POST"):
        form = LogEntryForm(request.POST, user=request.user)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.user = request.user
            entry.save()
            return redirect('food_log_home')
    return HttpResponseBadRequest(form.errors.as_text())


@login_required
@require_POST
def add_quick_entry(request):
    form = QuickEntryForm(request.POST)

    if form.is_valid():
        entry = form.save(commit=False)
        entry.user = request.user
        entry.save()
        return redirect("food_log_home")

    return HttpResponseBadRequest(form.errors.as_text())

@login_required
def manage_food_db(request):
    context = {
        "food_form": FoodForm(),
    }

    return render(
        request,
        "calorie_counter/manage_food_db.html",
        context
    )
