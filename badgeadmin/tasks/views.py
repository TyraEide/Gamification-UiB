from django.shortcuts import render, get_object_or_404
from gamification.models import Task

# Create your views here.

def index(request):
    content = [{"id": task.pk, "name": task.task_name} for task in Task.objects.all()]
    type = "task"
    return render(request, "index.html", {"content": content, "type": type})

def detail(request, task_id):
    task = get_object_or_404(Task, pk=task_id)
    return render(request, "tasks/detail.html", {"task": task})

def add(request):
    return render(request, "tasks/add.html")