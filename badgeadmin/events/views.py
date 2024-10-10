from django.shortcuts import render, get_object_or_404
from gamification.models import Event

# Create your views here.
def index(request):
    content = [{"id": event.pk, "name": event.task_name} for event in Event.objects.all()]
    type = "event"
    return render(request, "index.html", {"content": content, "type": type})

def detail(request, task_id):
    task = get_object_or_404(Event, pk=task_id)
    return render(request, "events/detail.html", {"task": task})

def add(request):
    return render(request, "events/add.html")