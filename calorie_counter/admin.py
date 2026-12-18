from django.contrib import admin
from .models import Food, LogEntry


@admin.register(Food)
class FoodAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "calories",
        "numUnits",
        "unit",
        "calories_per_unit",
    )


@admin.register(LogEntry)
class LogEntryAdmin(admin.ModelAdmin):
    list_display = (
        "food",
        "amount",
        "get_total_calories",
        "created_at",
    )
