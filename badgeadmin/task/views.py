from django.shortcuts import render, get_object_or_404
from gamification.models import Task
from sites import gamification_site
from django.contrib import admin
from gamification.gamification_changelist import GamificationChangeList
from gamification.admin import TaskAdmin
from django.contrib.admin.options import IncorrectLookupParameters

# Create your views here.

def change_list(request):
    model_admin = TaskAdmin(Task, gamification_site)
    try:
        cl = GamificationChangeList(
            request, Task,
            model_admin.list_display,
            model_admin.list_display_links, model_admin.list_filter,
            model_admin.date_hierarchy, model_admin.search_fields,
            model_admin.list_select_related, model_admin.list_per_page,
            model_admin.list_max_show_all, model_admin.list_editable,
            model_admin,
            model_admin.sortable_by, ''
        )
        cl.formset = None
    except IncorrectLookupParameters:
        cl = None
    is_popup = '_popup' in request.GET
    title = "Select task to change"
    
    context = {
        "is_popup": is_popup,
        "is_nav_sidebar_enabled": True,
        "title": title,
        "cl": cl,
        "opts": Task._meta
        }
    context.update(gamification_site.each_context(request))
    return render(request, "task/change_list.html", context)

def detail(request, task_id):
    task = get_object_or_404(Task, pk=task_id)
    return render(request, "task/detail.html", {"task": task})

def add(request):
    return render(request, "task/add.html")

def edit(request):
    return render(request, "task/add.html")