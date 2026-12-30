from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class Food(models.Model):
    """
    Food(name='Peanut Butter', calories=190, numUnits=32, unit='grams')
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="user_foods"
    )
    name = models.CharField(max_length=200)
    calories = models.DecimalField(
        max_digits=6,
        decimal_places=2,
    )
    protein = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=0,
    )
    carbs = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=0,
    )
    fat = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=0,
    )
    numUnits = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])

    class Unit(models.TextChoices):
        GRAMS = "g", "g"
        OUNCES = "oz", "oz"
        MILLI_LITER = "mL", "mL"
        FLUID_OUNCES = "fl oz", "fl oz"
        SERVING = (
            "serving",
            "Serving",
        )  # for things like single serve yogurts, single serve bag of chips, etc

    unit = models.CharField(
        max_length=20,
        choices=Unit.choices,
        default=Unit.GRAMS,
    )

    @property
    def calories_per_unit(self):
        return self.calories / self.numUnits

    @property
    def protein_per_unit(self):
        return self.protein / self.numUnits

    @property
    def carbs_per_unit(self):
        return self.carbs / self.numUnits

    @property
    def fat_per_unit(self):
        return self.fat / self.numUnits

    def __str__(self):
        return self.name


class LogEntry(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="log_entrys"
    )

    food = models.ForeignKey(
        Food,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )

    amount = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
    )

    description = models.CharField(
        max_length=200,
        blank=True,
    )

    estimated_calories = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def get_total_calories(self):
        if self.food is not None:
            return self.amount * self.food.calories_per_unit

        return self.estimated_calories

    @property
    def get_total_protein(self):
        if self.food is not None:
            return self.amount * self.food.protein_per_unit

        return 0

    @property
    def get_total_carbs(self):
        if self.food is not None:
            return self.amount * self.food.carbs_per_unit

        return 0

    @property
    def get_total_fat(self):
        if self.food is not None:
            return self.amount * self.food.fat_per_unit

        return 0

    @property
    def name(self):
        if self.food is not None:
            return self.food.name

        return self.description

    def clean(self):
        super().clean()

        if self.food_id is not None:
            # Regular food entry
            if self.amount is None or self.amount <= 0:
                raise ValidationError("A food entry requires a positive amount.")

            if self.estimated_calories is not None:
                raise ValidationError("A food entry cannot have estimated calories.")

        else:
            # Quick entry
            if not self.description.strip():
                raise ValidationError("A quick entry requires a description.")

            if self.estimated_calories is None:
                raise ValidationError("A quick entry requires estimated calories.")

            if self.estimated_calories < 0:
                raise ValidationError("Estimated calories cannot be negative.")

            if self.amount is not None:
                raise ValidationError("A quick entry cannot have an amount.")

    def __str__(self):
        if self.food is not None and self.amount is not None:
            return f"{self.food.name} - {self.amount.normalize():f} {self.food.unit}"

        return self.description or "Quick Entry"
