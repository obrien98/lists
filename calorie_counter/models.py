from django.db import models
from django.core.validators import MinValueValidator

# Create your models here.


class Food(models.Model):
    """
    Food(name='Peanut Butter', calories=190, numUnits=32, unit='grams')
    """
    name = models.CharField(max_length=200)
    calories = models.DecimalField(
        max_digits = 6,
        decimal_places = 2,
    )
    numUnits = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1)]
    )
    class Unit(models.TextChoices):
        GRAMS = "g", "g"
        OUNCES = "oz", "oz"
        MILLI_LITER = "mL", "mL"
        FLUID_OUNCES = "fl oz", "fl oz"
        SERVING = "serving", "Serving" # for things like single serve yogurts, single serve bag of chips, etc

    unit = models.CharField(
        max_length = 20,
        choices=Unit.choices,
        default=Unit.GRAMS,
    )

    @property
    def calories_per_unit(self):
        return self.calories / self.numUnits

    def __str__(self):
        return self.name


class LogEntry(models.Model):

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
        if self.food_id is not None:
            return self.amount * self.food.calories_per_unit

        return self.estimated_calories


    def __str__(self):
        return f"{self.food.name} - {self.amount.normalize()}{self.food.unit}"
