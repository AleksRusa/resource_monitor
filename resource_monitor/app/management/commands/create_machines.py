from django.core.management.base import BaseCommand
from app.models import Machine


class Command(BaseCommand):
    help = "Create 30 mock machines"

    def handle(self, *args, **kwargs):
        for i in range(1, 31):
            Machine.objects.get_or_create(
                name=f"Machine {i}", endpoint=f"http://mock:9000/machine/{i}"
            )
        self.stdout.write(self.style.SUCCESS("Created 30 machines"))
