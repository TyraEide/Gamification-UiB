from django.shortcuts import render, redirect
from django.urls import reverse
from gamification.models import Task
from sites import gamification_site
from gamification.changelist import GamificationChangeList
from gamification.admin import TaskAdmin
from django.contrib.admin.options import IncorrectLookupParameters
from django.contrib.auth.decorators import login_required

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