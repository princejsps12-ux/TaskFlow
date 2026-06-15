"""
Task API views.

All endpoints are authenticated and automatically scoped to the logged-in
user — a user can never see or touch another user's tasks.
"""
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .filters import TaskFilter
from .models import Task
from .serializers import TaskSerializer, TaskStatsSerializer
from .tasks import process_task


class TaskViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """
    list:     GET    /api/tasks/          (supports ?status= & ?task_type=)
    create:   POST   /api/tasks/
    retrieve: GET    /api/tasks/{id}/
    destroy:  DELETE /api/tasks/{id}/
    stats:    GET    /api/tasks/stats/
    """

    serializer_class = TaskSerializer
    filterset_class = TaskFilter

    def get_queryset(self):
        # Scope every query to the authenticated user.
        # (During schema generation `request` may be None.)
        if getattr(self, "swagger_fake_view", False) or self.request is None:
            return Task.objects.none()
        return Task.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        # Save with status=pending (the model default) and the current owner,
        # then enqueue the background job.
        task = serializer.save(owner=self.request.user)
        process_task.delay(task.id)
        print(f"[api] Enqueued task id={task.id} ('{task.title}') for processing")

    @action(detail=False, methods=["get"])
    def stats(self, request):
        """Return per-status counts for the logged-in user's tasks."""
        qs = self.get_queryset()
        counts = {
            "total": qs.count(),
            "pending": qs.filter(status=Task.Status.PENDING).count(),
            "processing": qs.filter(status=Task.Status.PROCESSING).count(),
            "completed": qs.filter(status=Task.Status.COMPLETED).count(),
            "failed": qs.filter(status=Task.Status.FAILED).count(),
        }
        serializer = TaskStatsSerializer(counts)
        return Response(serializer.data)
