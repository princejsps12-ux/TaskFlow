"""Task routes, wired through a DRF router.

The router registers the custom `stats` action *before* the detail route,
so GET /api/tasks/stats/ resolves to the stats endpoint rather than being
treated as a task with id="stats".
"""
from rest_framework.routers import DefaultRouter

from .views import TaskViewSet


router = DefaultRouter()
router.register(r"", TaskViewSet, basename="task")

urlpatterns = router.urls
