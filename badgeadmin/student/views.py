from django.shortcuts import render, redirect
from django.urls import reverse
from gamification.models import Student, StudentID
from gamification.admin import StudentAdmin
from sites import gamification_site
from gamification.changelist import GamificationChangeList
from django.contrib.admin.options import IncorrectLookupParameters
from django.contrib.auth.decorators import login_required

model_admin = StudentAdmin(Student, gamification_site)

# Create your views here.
@login_required
def change_list(request):
    return model_admin.changelist_view(request)

@login_required
def add(request):
    return redirect(reverse('student:change_list'))

@login_required
def edit(request):
    return redirect(reverse('student:change_list'))