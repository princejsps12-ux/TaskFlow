"""django-filter FilterSet enabling ?status= and ?task_type= query params."""
from django_filters import rest_framework as filters

from .models import Task


class TaskFilter(filters.FilterSet):
    status = filters.ChoiceFilter(choices=Task.Status.choices)
    task_type = filters.ChoiceFilter(choices=Task.TaskType.choices)

    class Meta:
        model = Task
        fields = ("status", "task_type")
