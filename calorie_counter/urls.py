
# standard library imports
from django.urls import path

# local project imports
from . import views as calorie_counter_views

urlpatterns = [
    path('FoodLog/', calorie_counter_views.index, name='food_log_home'),
    path('addFood/', calorie_counter_views.add_food, name='add_food'),
    path('addLogEntry/', calorie_counter_views.add_log_entry, name='add_log_entry'),
    path(
        "addQuickEntry/",
        calorie_counter_views.add_quick_entry,
        name="add_quick_entry",
    ),

    path(
        "manage-food/",
        calorie_counter_views.manage_food_db,
        name="manage_food_db"
    ),
]
