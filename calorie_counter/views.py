from django.shortcuts import render, redirect
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.http import HttpResponseBadRequest

from .models import Food, LogEntry
from .forms import FoodForm, LogEntryForm, QuickEntryForm

# Create your views here.
def index(request):

    # get LogEntry data
    today = timezone.localdate()
    daily_log = LogEntry.objects.filter(created_at__date=today).select_related("food")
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
        'log_entry_form' : LogEntryForm(),
        "quick_entry_form": QuickEntryForm()
    }
    return render(request, 'calorie_counter/index.html', context)

def add_food(request):
    if(request.method == "POST"):
        form = FoodForm(request.POST)
        if form.is_valid():
            form.save()
    return redirect('food_log_home')

def add_log_entry(request):
    if(request.method == "POST"):
        form = LogEntryForm(request.POST)
        if form.is_valid():
            form.save()
    return redirect('food_log_home')


@require_POST
def add_quick_entry(request):
    form = QuickEntryForm(request.POST)

    if form.is_valid():
        form.save()
        return redirect("food_log_home")

    return HttpResponseBadRequest(form.errors.as_text())
