from django.shortcuts import render, redirect
from django.urls import reverse
from gamification.models import Badge, HasBadge, Student
from util import run_select_students
import mittuib
from sites import gamification_site
from gamification.admin import BadgeAdmin
from gamification.changelist import GamificationChangeList
from django.contrib.admin.options import IncorrectLookupParameters
from django.contrib.auth.decorators import login_required

model_admin = BadgeAdmin(Badge, gamification_site)

# Create your views here.
@login_required
def change_list(request):
    return model_admin.changelist_view(request)

# Move to app hasBadge instead
@login_required
def register_hasbadge(request):
    badges = Badge.objects.all()
    print("Badges fetched", badges)

    for badge in badges:
        students = run_select_students(command=badge.badge_req_code)
        print("Students fetched:", students)

        for student_id_id in students:
            student = Student.objects.get(student_id_id=student_id_id)
            HasBadge.objects.get_or_create(student=student, badge=badge)

    return redirect(reverse('badge:change_list'))

@login_required
def add(request):
    return redirect(reverse("badge:change_list"))

@login_required
def edit(request):
    return redirect(reverse("badge:change_list"))