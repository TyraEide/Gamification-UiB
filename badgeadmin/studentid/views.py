from django.shortcuts import render, redirect
from django.urls import reverse
from gamification.models import StudentID
from django.utils import timezone
import mittuib
from gamification.admin import StudentIDAdmin
from sites import gamification_site
from gamification.gamification_changelist import GamificationChangeList
from django.contrib.admin.options import IncorrectLookupParameters
import json
from django.utils.dateparse import parse_datetime


# Create your views here.
def change_list(request):
    model_admin = StudentIDAdmin(StudentID, gamification_site)
    try:
        cl = GamificationChangeList(
            request, StudentID,
            model_admin.list_display,
            model_admin.list_display_links, model_admin.list_filter,
            model_admin.date_hierarchy, model_admin.search_fields,
            model_admin.list_select_related, model_admin.list_per_page,
            model_admin.list_max_show_all, model_admin.list_editable,
            model_admin,
            model_admin.sortable_by, '',
        )
        cl.formset = None
    except IncorrectLookupParameters:
        cl = None
    is_popup = '_popup' in request.GET
    title = "Select student ID to change"
    
    context = {
        "is_popup": is_popup,
        "is_nav_sidebar_enabled": True,
        "title": title,
        "cl": cl,
        "opts": StudentID._meta,
        }
    context.update(gamification_site.each_context(request))
    return render(request, "studentid/change_list.html", context)

def add(request):
    return render(request, "event/add.html")

def edit(request):
    return render(request, "event/add.html")

def import_studentids(request):
    if request.method == 'GET':
        studentids = mittuib.import_studentids()
        print(studentids)
        items = [
            {
                "sid": studentid["sid"], 
                "mittuib_id": studentid["mittuib_id"]
            } for studentid in studentids]
        is_popup = '_popup' in request.GET
        title = "Import student IDs from MittUiB"
        context = {
            "is_popup": is_popup,
            "title": title,
            "items": items,
            }
        context.update(gamification_site.each_context(request))
        return render(request, "studentid/import.html", context)
    if request.method == 'POST':
        form_data = request.POST.getlist('_selected_action')
        for data_str in form_data:
            print(data_str)
            json_str = data_str.replace("'", '"')
            print(json_str)
            data = json.loads(json_str)
            StudentID.objects.get_or_create(
                sid=data['sid'], 
                mittuib_id=data['mittuib_id']
            )

        return redirect(reverse('studentid:change_list'))

def importing(request):
    return render(request, "badge/add.html", {})