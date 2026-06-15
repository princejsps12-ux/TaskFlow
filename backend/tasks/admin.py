from django.contrib import admin

from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "task_type", "status", "owner", "created_at", "completed_at")
    list_filter = ("status", "task_type", "created_at")
    search_fields = ("title", "description", "owner__email")
    readonly_fields = ("created_at", "completed_at")
