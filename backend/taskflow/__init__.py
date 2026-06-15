# Ensure the Celery app is loaded when Django starts so that shared_task
# decorators throughout the project use this app instance.
from .celery import app as celery_app

__all__ = ("celery_app",)
