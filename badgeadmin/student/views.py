from django.shortcuts import render, redirect
from django.urls import reverse
from gamification.models import Student, StudentID
from gamification.admin import StudentAdmin
from sites import gamification_site
from gamification.gamification_changelist import GamificationChangeList
from django.contrib.admin.options import IncorrectLookupParameters
from django.contrib.auth.decorators import login_required

# Create your views here.
@login_required
def change_list(request):
    model_admin = StudentAdmin(Student, gamification_site)
    try:
        cl = GamificationChangeList(
            request, 
            Student,
            model_admin.list_display,
            model_admin.list_display_links, 
            model_admin.list_filter,
            model_admin.date_hierarchy, 
            model_admin.search_fields,
            model_admin.list_select_related, 
            model_admin.list_per_page,
            model_admin.list_max_show_all, 
            model_admin.list_editable,
            model_admin,
            model_admin.sortable_by, 
            '',
        )
        cl.formset = None
    except IncorrectLookupParameters:
        cl = None
    is_popup = '_popup' in request.GET
    title = "Select student to change"
    
    context = {
        "is_popup": is_popup,
        "is_nav_sidebar_enabled": True,
        "title": title,
        "cl": cl,
        "opts": Student._meta,
        }
    context.update(gamification_site.each_context(request))
    return render(request, "student/change_list.html", context)

@login_required
def add(request):
    return redirect(reverse('student:change_list'))

@login_required
def edit(request):
    return redirect(reverse('student:change_list'))