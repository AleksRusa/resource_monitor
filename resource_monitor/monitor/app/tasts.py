import logging
import os
import requests
from celery import Celery
from celery.schedules import crontab
from django.utils import timezone
from datetime import timedelta

from .models import Machine, Metric, Incident

logger = logging.getLogger("tasks.py")

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "monitor.settings")
app = Celery("monitor")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

POLL_INTERVAL_MIN = 15


@app.on_after_finalize.connect
def setup_periodic_tasks(sender, **kwargs):
    sender.add_periodic_task(
        60 * POLL_INTERVAL_MIN, poll_all_machines.s(), name="poll-every-15-mins"
    )


@app.task
def poll_all_machines():
    machines = Machine.objects.all()


@app.task
def poll_machine(machine_id):
    try:
        m = Machine.objects.get(id=machine_id)
    except Machine.DoesNotExist:
        logger.warning(f"machine - {m} does not exists")
    try:
        resp = requests.get(m.endpoint, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        cpu = int(data.get("cpu", 0))
        mem = int(str(data.get("mem", "0%")).strip().rstrip("%"))
        disk = int(str(data.get("disk", "0%")).strip().rstrip("%"))
        uptime = data.get("uptime", "")
        metric = Metric.objects.create(
            machine=m, cpu=cpu, mem_percent=mem, disk_percent=disk, uptime=uptime
        )
        evaluate_incidents(metric)
    except Exception as e:
        logging.error("Failed to poll machine %s: %s", machine_id, e)


def create_incident_if_not_exists(machine, incident_type, details=None):
    exists = Incident.objects.filter(
        machine=machine, type=incident_type, active=True
    ).exists()
    if not exists:
        Incident.objects.create(machine=machine, type=incident_type, details=details)
        logger.info("created new incedent")


def evaluate_incidents(metric: Metric):
    m = metric.machine
    now = timezone.now()

    if metric.cpu > 85:
        logger.info(
            f"occured an incident on machine - {metric.machine}, cpu = {metric.cpu}%"
        )
        create_incident_if_not_exists(
            m, "cpu", {"cpu": metric.cpu, "ts": metric.ts.isoformat()}
        )

    mem_window = now - timedelta(minutes=30)
    mem_metrics = Metric.objects.filter(machine=m, ts__gte=mem_window).order_by("ts")
    if mem_metrics.exists():
        if all(x.mem_percent > 90 for x in mem_metrics):
            logger.info(
                f"memory using percent on machine - {metric.machine} greater then 90% for 30 minutes"
            )
            create_incident_if_not_exists(m, "mem", {"since": mem_window.isoformat()})

    disk_window = now - timedelta(hours=2)
    disk_metrics = Metric.objects.filter(machine=m, ts__gte=disk_window).order_by("ts")
    if disk_metrics.exists():
        if all(x.disk_percent > 95 for x in disk_metrics):
            logger.info(
                f"disk using percent on machine - {metric.machine} greater then 95% for 2 hours"
            )
            create_incident_if_not_exists(m, "disk", {"since": disk_window.isoformat()})
