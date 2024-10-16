from django.shortcuts import render, get_object_or_404
from gamification.models import Badge, HasBadge, Student
from util import run_select_students
import mittuib
from sites import gamification_site
from gamification.admin import BadgeAdmin
from gamification.gamification_changelist import GamificationChangeList
from django.contrib.admin.options import IncorrectLookupParameters

# Create your views here.
def change_list(request):
    model_admin = BadgeAdmin(Badge, gamification_site)
    try:
        cl = GamificationChangeList(
            request, Badge,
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
    title = "Select badge to change"
    
    context = {
        "is_popup": is_popup,
        "is_nav_sidebar_enabled": True,
        "title": title,
        "cl": cl,
        "opts": Badge._meta,
        }
    context.update(gamification_site.each_context(request))
    return render(request, "badge/change_list.html", context)

def detail(request, badge_id):
    badge = get_object_or_404(Badge, pk=badge_id)
    return render(request, "badge/detail.html", {"badge": badge})

def award(request):
    badges = Badge.objects.all()
    print("Badges fetched", badges)

    for badge in badges:
        students = run_select_students(command=badge.badge_req_code)
        print("Students fetched:", students)

        for student_sid in students:
            student = Student.objects.get(student_sid=student_sid[0])
            HasBadge.objects.get_or_create(student=student, badge=badge)

    return render(request, "badge/award.html", {})

# Register all students from the course in the database
# TODO: Make login required
def register_students(request):
    mittuib.register_students()
    return render(request, 'badge/script.html', {})

def register_donetask(request):
    mittuib.register_donetask()
    return render(request, 'badge/script.html', {})

def add(request):
    return render(request, "badge/add.html", {})

def edit(request):
    return render(request, "badge/add.html", {})
# def create_badge(request):
#     return render(request)