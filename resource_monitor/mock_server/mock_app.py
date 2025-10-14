import random
import time

from fastapi import FastAPI


app = FastAPI()


SERVER_START_TIME = time.time()


def get_metrics(machine_id: int):
    uptime_seconds = int(time.time() - SERVER_START_TIME)
    days, remainder = divmod(uptime_seconds, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, seconds = divmod(remainder, 60)

    cpu = random.randint(0, 100)
    mem = f"{random.randint(0, 100)}%"
    disk = f"{random.randint(0, 100)}%"
    uptime = f"{days}d {hours}h {minutes}mm {seconds}s"

    return {
        "cpu": cpu,
        "mem": mem,
        "disk": disk,
        "uptime": uptime,
        "machine_id": machine_id,
    }


@app.get("/mock/machine/{machine_id}")
def machine_metrics(machine_id: int):
    return get_metrics(machine_id)
