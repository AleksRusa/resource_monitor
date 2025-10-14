import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "monitor.settings")

app = Celery("monitor")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks(["app"])

app.conf.beat_schedule = {
    "poll-every-15-mins": {
        "task": "app.tasks.poll_all_machines",
        "schedule": 900.0,
    },
}
