import random
import time

from django.core.management.base import BaseCommand
from app.models import Machine
from django.http import JsonResponse


SERVER_START_TIME = time.time()


class Command(BaseCommand):
    help = "Create 30 mock machines"

    def handle(self, *args, **kwargs):
        for i in range(1, 31):
            Machine.objects.get_or_create(
                name=f"Machine {i}", endpoint=f"http://mock:9000/machine/{i}"
            )
        self.stdout.write(self.style.SUCCESS("Created 30 machines"))


def mock_machine_data(request, mid):
    uptime_seconds = int(time.time() - SERVER_START_TIME)
    days, remainder = divmod(uptime_seconds, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, seconds = divmod(remainder, 60)

    cpu = random.randint(0, 100)
    mem = f"{random.randint(0, 100)}%"
    disk = f"{random.randint(0, 100)}%"
    uptime = f"{days}d {hours}h {minutes}mm {seconds}s"

    return JsonResponse({"cpu": cpu, "mem": mem, "disk": disk, "uptime": uptime})
