"""Root URL configuration for the TaskFlow project."""
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def health(_request):
    """Lightweight health check used by the platform / load balancer."""
    return JsonResponse({"status": "ok", "service": "taskflow-api"})


urlpatterns = [
    path("", health, name="health"),
    path("api/health/", health, name="api-health"),
    path("admin/", admin.site.urls),
    path("api/auth/", include("accounts.urls")),
    path("api/tasks/", include("tasks.urls")),
]
