from django.shortcuts import render, get_object_or_404
from gamification.models import Badge, HasBadge, Student
from util import run_select_students
import mittuib

# Create your views here.
def index(request):
    content = [{"id": badge.pk, "name": badge.badge_name} for badge in Badge.objects.all()]
    type = "badge"
    return render(request, "index.html", {"content": content, "type": type})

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

def add(request):
    return render(request, "badges/add.html", {})
# def create_badge(request):
#     return render(request)