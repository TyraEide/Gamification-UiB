from django.shortcuts import render, redirect
from django.urls import reverse
from gamification.models import StudentID
import mittuib
from gamification.admin import StudentIDAdmin
from sites import gamification_site
from gamification.changelist import GamificationChangeList
from django.contrib.admin.options import IncorrectLookupParameters
import json
from django.contrib.auth.decorators import login_required

model_admin = StudentIDAdmin(StudentID, gamification_site)

# Create your views here.
@login_required
def change_list(request):
    return model_admin.changelist_view(request)

@login_required
def add(request):
    return redirect(reverse("studentid:change_list"))

@login_required
def edit(request):
    return redirect(reverse("studentid:change_list"))

@login_required
def import_studentids(request):
    if request.method == 'GET':
        studentids = mittuib.import_studentids()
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
            json_str = data_str.replace("'", '"')
            data = json.loads(json_str)
            StudentID.objects.get_or_create(
                sid=data['sid'], 
                mittuib_id=data['mittuib_id']
            )

        return redirect(reverse('studentid:change_list'))