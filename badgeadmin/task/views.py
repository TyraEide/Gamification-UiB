from django.shortcuts import render, redirect
from django.urls import reverse
from gamification.models import Task
from sites import gamification_site
from gamification.admin import TaskAdmin
from django.contrib.auth.decorators import login_required
import mittuib
import json

model_admin = TaskAdmin(Task, gamification_site)

# Create your views here.
@login_required
def change_list(request):
    return model_admin.changelist_view(request)

@login_required
def add(request):
    return redirect(reverse("task:change_list"))

@login_required
def edit(request):
    return redirect(reverse("task:change_list"))

@login_required
def import_tasks(request):
    if request.method == "GET":
        tasks = mittuib.import_tasks()
        items = [
            {
                "task_name": task["task_name"],
                "task_mittuib_id": task["task_mittuib_id"]
            } for task in tasks
        ]

        context = {
            "title": "Import tasks from MittUiB",
            "items": items,
        }
        context.update(gamification_site.each_context(request))
        return render(request, "task/import.html", context)
    if request.method == "POST":
        form_data = request.POST.getlist('_selected_action')
        for data_str in form_data:
            json_str = data_str.replace("'", '"')
            data = json.loads(json_str)
            Task.objects.get_or_create(
                task_name=data["task_name"], 
                task_mittuib_id=data["task_mittuib_id"])
            
        return redirect(reverse("task:change_list"))
