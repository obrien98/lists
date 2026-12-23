# Library imports
from django import forms
from django.db.models.functions import Lower

# Local project imports
from .models import Food, LogEntry


class FoodForm(forms.ModelForm):
    class Meta:
        model = Food
        fields = ["name", "calories", "numUnits", "unit"]

        labels = {
            "numUnits": "Serving Size",
            "unit": "",
            "calories": "Calories",
        }

        widgets = {
            "name": forms.TextInput({
                "placeholder": "Peanut Butter",
            }),
            "calories": forms.TextInput({
                "placeholder": "190",
                "class": "small-width-input",
            }),
            "numUnits": forms.TextInput({
                "placeholder": "32",
                "class": "small-width-input",
            }),
        }


# Custom dropdown widget
class FoodSelect(forms.Select):
    def create_option(self, *args, **kwargs):
        option = super().create_option(*args, **kwargs)

        value = option["value"]

        if hasattr(value, "instance"):
            food = value.instance

            option["attrs"]["data-unit"] = food.unit
            option["attrs"]["data-amount"] = food.numUnits
            option["attrs"]["data-calories"] = food.calories

        return option


class LogEntryForm(forms.ModelForm):
    class Meta:
        model = LogEntry
        fields =  ["food", "amount"]

        widgets = {
            "food": FoodSelect(),
        }

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["food"].empty_label = "Select a Food"
        self.fields["food"].queryset = (
            self.fields["food"].queryset
            .filter(user=user)
            .order_by(Lower("name"), "name")
        )

class QuickEntryForm(forms.ModelForm):
    class Meta:
        model = LogEntry
        fields = ["description", "estimated_calories"]

        widgets = {
            "description": forms.TextInput(
                attrs={"placeholder": "Description"}
            ),
            "estimated_calories": forms.NumberInput(
                attrs={"placeholder": "Calories", "min": 0}
            ),
        }
