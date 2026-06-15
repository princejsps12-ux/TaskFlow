"""
Celery application bootstrap.

This module wires Celery up to Django: it loads settings (every CELERY_*
key in settings.py becomes Celery config) and auto-discovers `tasks.py`
modules inside the installed apps.
"""
import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "taskflow.settings")

app = Celery("taskflow")

# Pull configuration from Django settings, using the CELERY_ namespace.
app.config_from_object("django.conf:settings", namespace="CELERY")

# Find and register tasks from all installed apps (e.g. tasks/tasks.py).
app.autodiscover_tasks()


@app.task(bind=True, ignore_result=True)
def debug_task(self):
    """A trivial task useful for confirming the worker is wired up."""
    print(f"Request: {self.request!r}")
