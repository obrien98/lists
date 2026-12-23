from decimal import Decimal
from random import choice

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from django.conf import settings
from django.utils import timezone

from calorie_counter.models import Food, LogEntry


class Command(BaseCommand):
    help = "Populate today's food log with sample development data"

    def add_arguments(self, parser):
        parser.add_argument("username", type=str)

    def handle(self, *args, **options):

        # Prevent execution in production
        if not settings.DEBUG:
            raise CommandError(
                "This command is only available in development."
            )

        # Retrieve user
        User = get_user_model()

        try:
            user = User.objects.get(
                username=options["username"]
            )
        except User.DoesNotExist:
            raise CommandError("User not found.")

        today = timezone.localdate()

        saved_count = 0
        quick_count = 0

        # -----------------------------------
        # Generate saved food entries
        # -----------------------------------

        foods = Food.objects.filter(
            user=user
        ).order_by("name")[:8]

        multipliers = [
            Decimal("0.5"),
            Decimal("1"),
            Decimal("1.5"),
            Decimal("2"),
        ]

        for food in foods:

            amount = Decimal(food.numUnits) * choice(multipliers)
            amount = min(amount, Decimal("9999.99"))

            _, created = LogEntry.objects.get_or_create(
                user=user,
                food=food,
                description="[Demo] Saved food entry",
                created_at__date=today,
                defaults={
                    "amount": amount,
                },
            )

            if created:
                saved_count += 1

        # -----------------------------------
        # Generate quick entries
        # -----------------------------------

        sample_entries = [
            ("[Demo] Breakfast sandwich", 350),
            ("[Demo] Yogurt", 150),
            ("[Demo] Chicken and rice", 450),
            ("[Demo] Protein bar", 200),
            ("[Demo] Pasta", 500),
        ]

        for description, calories in sample_entries:

            _, created = LogEntry.objects.get_or_create(
                user=user,
                description=description,
                created_at__date=today,
                food=None,
                defaults={
                    "estimated_calories": calories,
                },
            )

            if created:
                quick_count += 1

        # -----------------------------------
        # Report results
        # -----------------------------------

        self.stdout.write(
            self.style.SUCCESS(
                f"Created {saved_count} saved food entries "
                f"and {quick_count} quick entries."
            )
        )
