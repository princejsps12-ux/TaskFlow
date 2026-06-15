"""
Celery tasks for background processing.

`process_task` is the worker job enqueued whenever a Task is created. It
walks the task through its lifecycle (processing -> completed/failed),
simulates real work with a short sleep, sets completed_at, and fires an
email notification on success.
"""
import random
import time

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from .models import Task


@shared_task(bind=True, max_retries=0)
def process_task(self, task_id):
    """Process a single Task by id, simulating asynchronous work."""
    print(f"[worker] Received job for task id={task_id}")

    try:
        task = Task.objects.get(pk=task_id)
    except Task.DoesNotExist:
        # The task may have been deleted before the worker picked it up.
        print(f"[worker] Task id={task_id} no longer exists — skipping.")
        return

    # 1) Mark as processing.
    task.status = Task.Status.PROCESSING
    task.save(update_fields=["status"])
    print(f"[worker] Task id={task_id} ('{task.title}') -> PROCESSING")

    try:
        # 2) Simulate doing real work (5–10 seconds).
        work_seconds = random.randint(5, 10)
        print(f"[worker] Task id={task_id} working for {work_seconds}s "
              f"(type={task.task_type})...")
        time.sleep(work_seconds)

        # 3) Mark as completed.
        task.status = Task.Status.COMPLETED
        task.completed_at = timezone.now()
        task.error_message = ""
        task.save(update_fields=["status", "completed_at", "error_message"])
        print(f"[worker] Task id={task_id} -> COMPLETED")

        # 4) Notify the owner by email (console backend prints this).
        _send_completion_email(task)

    except Exception as exc:  # noqa: BLE001 — we want to record any failure.
        task.status = Task.Status.FAILED
        task.completed_at = timezone.now()
        task.error_message = str(exc)
        task.save(update_fields=["status", "completed_at", "error_message"])
        print(f"[worker] Task id={task_id} -> FAILED ({exc})")


def _send_completion_email(task):
    """Send a completion notification to the task owner."""
    send_mail(
        subject=f"Your task '{task.title}' is complete",
        message=(
            f"Hi,\n\n"
            f"Your {task.get_task_type_display()} task '{task.title}' "
            f"(id={task.id}) finished successfully at {task.completed_at}.\n\n"
            f"— TaskFlow"
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[task.owner.email],
        fail_silently=False,
    )
    print(f"[worker] Sent completion email for task id={task.id} "
          f"to {task.owner.email}")
