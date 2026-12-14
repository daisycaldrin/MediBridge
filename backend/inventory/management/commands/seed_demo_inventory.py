
from datetime import date

from django.core.management.base import BaseCommand
from facilities.models import Facility
from inventory.models import InventoryItem


class Command(BaseCommand):
    help = "Add demo inventory to MediBridge facilities"

    def handle(self, *args, **options):

        demo_stock = {
            "MediBridge Demo General Hospital": [
                ("Amoxicillin 500mg", "medication", 300, "Capsules", 50),
                ("Examination gloves", "protective", 1000, "Pairs", 200),
                ("Surgical masks", "protective", 800, "Pieces", 150),
                ("Syringes 5ml", "supplies", 400, "Pieces", 80),
                ("IV fluids", "supplies", 200, "Bags", 30),
                ("Cotton wool", "supplies", 100, "Rolls", 20),
                ("Disposable aprons", "protective", 150, "Pieces", 30),
                ("Gauze bandages", "supplies", 250, "Rolls", 50),
                ("Hand sanitiser", "supplies", 100, "Bottles", 20),
                ("Surgical gloves", "protective", 500, "Pairs", 100),
            ],
            "MediBridge Demo Health Centre": [
                ("Amoxicillin 500mg", "medication", 50, "Capsules", 30),
                ("Examination gloves", "protective", 200, "Pairs", 100),
                ("Surgical masks", "protective", 150, "Pieces", 50),
                ("Syringes 5ml", "supplies", 80, "Pieces", 40),
                ("IV fluids", "supplies", 30, "Bags", 20),
                ("Cotton wool", "supplies", 20, "Rolls", 10),
                ("Disposable aprons", "protective", 30, "Pieces", 15),
                ("Gauze bandages", "supplies", 50, "Rolls", 20),
                ("Hand sanitiser", "supplies", 25, "Bottles", 10),
                ("Surgical gloves", "protective", 100, "Pairs", 40),
            ],
        }

        expiry = date(2028, 12, 31)
        created = 0
        skipped = 0

        for facility_name, items in demo_stock.items():
            try:
                facility = Facility.objects.get(name=facility_name)
            except Facility.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING(
                        f"Facility not found: {facility_name}"
                    )
                )
                continue

            for name, category, quantity, unit, minimum in items:
                item, was_created = InventoryItem.objects.get_or_create(
                    facility=facility,
                    name=name,
                    batch_number=f"DEMO-{facility.id}-{name[:12].upper()}",
                    defaults={
                        "category": category,
                        "description": "Fictional MediBridge demonstration stock.",
                        "quantity": quantity,
                        "unit": unit,
                        "minimum_stock_level": minimum,
                        "expiry_date": expiry,
                    },
                )

                if was_created:
                    created += 1
                else:
                    skipped += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Import complete. Created: {created}. Skipped: {skipped}."
            )
        )
