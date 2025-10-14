from django.db import models
from django.utils import timezone


class Machine(models.Model):
    name = models.CharField(max_length=200)
    endpoint = models.URLField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Metric(models.Model):
    machine = models.ForeignKey(
        Machine, on_delete=models.CASCADE, related_name="metrics"
    )
    cpu = models.IntegerField()
    mem_percent = models.IntegerField()
    disk_percent = models.IntegerField()
    uptime = models.CharField(max_length=100)
    ts = models.DateTimeField(default=timezone.now)

    class Meta:
        indexes = [
            models.Index(fields=["machine", "-ts"]),
        ]


class Incident(models.Model):
    TYPE_CHOICES = [
        ("cpu", "CPU"),
        ("mem", "Memory"),
        ("disk", "Disk"),
    ]
    machine = models.ForeignKey(
        Machine, on_delete=models.CASCADE, related_name="incidents"
    )
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    start_time = models.DateTimeField(default=timezone.now)
    end_time = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    details = models.JSONField(null=True, blank=True)

    class Meta:
        unique_together = (
            "machine",
            "type",
            "is_active",
        )

    def close(self):
        self.is_active = False
        self.end_time = timezone.now()
        self.save()


class User(models.Model):
    email = models.EmailField(unique=True, db_index=True)
    password = models.CharField(max_length=128)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email
