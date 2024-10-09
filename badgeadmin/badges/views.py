from django.shortcuts import render, get_object_or_404
from django.template import loader
from django.http import HttpResponse, Http404
from gamification.models import Badge, Task, DoneTask, HasBadge, Student
from util import run_select_students
import mittuib

# Create your views here.
def index(request):
    ordered_badge_list = Badge.objects.order_by("badge_name")
    context = {"ordered_badge_list": ordered_badge_list}
    return render(request, "badges/index.html", context)

def detail(request, badge_id):
    badge = get_object_or_404(Badge, pk=badge_id)
    return render(request, "badges/detail.html", {"badge": badge})

def award(request):
    badges = Badge.objects.all()
    print("Badges fetched", badges)

    for badge in badges:
        students = run_select_students(command=badge.badge_req_code)
        print("Students fetched:", students)

        for student_sid in students:
            student = Student.objects.get(student_sid=student_sid[0])
            HasBadge.objects.get_or_create(student=student, badge=badge)

    return render(request, "badges/award.html", {})

# Register all students from the course in the database
# TODO: Make login required
def register_students(request):
    mittuib.register_students()
    return render(request, 'badges/script.html', {})

def register_donetask(request):
    mittuib.register_donetask()
    return render(request, 'badges/script.html', {})

def tasks_index(request):
    return render(request, 'badges/tasks/index.html', {})

def tasks_detail(request, task_id):
    task = get_object_or_404(Task, pk=task_id)
    return render(request, 'badges/tasks/detail.html', {})

# def create_badge(request):
#     return render(request)