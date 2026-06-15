"""Serializers for the Task resource and the stats response."""
from rest_framework import serializers

from .models import Task


class TaskSerializer(serializers.ModelSerializer):
    # Friendly, human-readable versions of the choice fields.
    task_type_display = serializers.CharField(source="get_task_type_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Task
        fields = (
            "id",
            "title",
            "description",
            "task_type",
            "task_type_display",
            "status",
            "status_display",
            "error_message",
            "created_at",
            "completed_at",
        )
        # The client only ever supplies title/description/task_type — the
        # rest is managed by the server and the Celery worker.
        read_only_fields = (
            "id",
            "status",
            "error_message",
            "created_at",
            "completed_at",
        )


class TaskStatsSerializer(serializers.Serializer):
    """Shape of the GET /api/tasks/stats/ response."""

    total = serializers.IntegerField()
    pending = serializers.IntegerField()
    processing = serializers.IntegerField()
    completed = serializers.IntegerField()
    failed = serializers.IntegerField()
