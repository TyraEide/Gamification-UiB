from django.shortcuts import render, get_object_or_404
from gamification.models import Event

# Create your views here.
def index(request):
    content = Event.objects.all()
    return render(request, "events/index.html", {"content": content})

def detail(request, task_id):
    task = get_object_or_404(Event, pk=task_id)
    return render(request, "events/detail.html", {"task": task})

def add(request):
    return render(request, "events/add.html")