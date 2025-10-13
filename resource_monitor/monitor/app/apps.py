import time

from django.apps import AppConfig

MOCK_SERVER_START_TIME = None


class AppConfigMonitor(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "app"

    def ready(self):
        MOCK_SERVER_START_TIME = time.time()
