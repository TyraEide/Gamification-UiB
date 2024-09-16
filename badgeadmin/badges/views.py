from django.shortcuts import render, get_object_or_404
from django.template import loader
from django.http import HttpResponse, Http404
from .models import Badge, Task, DoneTask, HasBadge, Student
from util import run_sql_command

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
        students = run_sql_command(command=badge.badge_req_code)
        print("Students fetched:", students)

        for student_sid in students:
            student = Student.objects.get(student_sid=student_sid[0])
            HasBadge.objects.get_or_create(student=student, badge=badge)

    return render(request, "badges/award.html", {})


# def award1(request):
#     student = Student.objects.get(student_sid="kid016")
#     badge = Badge.objects.get(badge_name="Godkjent Lab2")
#     b = HasBadge(student=student, badge=badge)
#     b.save()
#     return render(request, "badges/award.html", {})

# def award2(request):
#     student = Student.objects.get(student_sid="tfeide")
#     badge = Badge.objects.get(badge_name="Godkjent Lab1")
#     b = HasBadge(student=student, badge=badge)
#     b.save()
#     return render(request, "badges/award.html", {})

