from django.shortcuts import render, get_object_or_404
from django.template import loader
from django.http import HttpResponse, Http404
from .models import Badge, Task, DoneTask, HasBadge, Student

# Create your views here.
def index(request):
    ordered_badge_list = Badge.objects.order_by("badge_name")
    context = {"ordered_badge_list": ordered_badge_list}
    return render(request, "badges/index.html", context)

def detail(request, badge_id):
    badge = get_object_or_404(Badge, pk=badge_id)
    return render(request, "badges/detail.html", {"badge": badge})

def award(request):
    done_tasks = DoneTask.objects.all()
    print("Tasks fetched", done_tasks)
    students = Student.objects.all()
    print("Students fetched", students)


    for student in students:
        student_tasks = done_tasks.filter(student_id=student)
        for task in student_tasks:
            b = HasBadge(student=student, task=task) #Should this be how verification is done?
            b.save()

    return render(request, "badges/award.html", {})

def awardAlternative(request):
    badges = Badge.objects.all()
    print("Badges fetched", badges)
    students = Student.objects.all()
    print("Students fetched", students)

    for badge in badges:
        for student in students:
            #Run sql code with student as argument.
            print()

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

