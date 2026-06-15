"""The Task model — a unit of background work owned by a user."""
from django.conf import settings
from django.db import models


class Task(models.Model):
    class TaskType(models.TextChoices):
        EMAIL = "email", "Email"
        REPORT = "report", "Report"
        DATA_PROCESSING = "data_processing", "Data Processing"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tasks",
    )
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    task_type = models.CharField(
        max_length=32,
        choices=TaskType.choices,
    )
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.PENDING,
    )
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return f"[{self.get_status_display()}] {self.title} ({self.owner_id})"
