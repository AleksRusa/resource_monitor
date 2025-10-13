import random
import time

from django.http import JsonResponse

from .apps import MOCK_SERVER_START_TIME


def mock_machine_data(request, mid):
    uptime_seconds = int(time.time() - MOCK_SERVER_START_TIME)
    days, remainder = divmod(uptime_seconds, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, seconds = divmod(remainder, 60)

    cpu = random.randint(0, 100)
    mem = f"{random.randint(0, 100)}%"
    disk = f"{random.randint(0, 100)}%"
    uptime = f"{days}d {hours}h {minutes}mm {seconds}s"

    return JsonResponse({"cpu": cpu, "mem": mem, "disk": disk, "uptime": uptime})
