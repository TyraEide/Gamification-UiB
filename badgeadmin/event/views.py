from django.shortcuts import render, redirect
from django.urls import reverse
from gamification.models import Event, EventType
from django.utils import timezone
import mittuib
from gamification.admin import EventAdmin
from sites import gamification_site
from gamification.changelist import GamificationChangeList
from django.contrib.admin.options import IncorrectLookupParameters
import json
from django.utils.dateparse import parse_datetime
from django.contrib.auth.decorators import login_required

model_admin = EventAdmin(Event, gamification_site)

# Create your views here.
@login_required
def change_list(request):
    return model_admin.changelist_view(request)

@login_required
def add(request):
    return redirect(reverse("event:change_list"))

@login_required
def edit(request):
    return redirect(reverse("event:change_list"))

@login_required
def import_events(request):
    if request.method == 'GET':
        events = mittuib.import_events()
        items = [
            {
                "event_name": event["event_name"], 
                "event_start": event["event_start"], 
                "event_end": event["event_end"]
            } for event in events]
        is_popup = '_popup' in request.GET
        title = "Import events from MittUiB"
        context = {
            "is_popup": is_popup,
            "title": title,
            "items": items,
            }
        context.update(gamification_site.each_context(request))
        return render(request, "event/import.html", context)
    if request.method == 'POST':
        form_data = request.POST.getlist('_selected_action')
        for data_str in form_data:
            json_str = data_str.replace("'", '"')
            data = json.loads(json_str)
            Event.objects.get_or_create(
                event_name=data['event_name'], 
                event_start=parse_datetime(data['event_start']), 
                event_end=parse_datetime(data['event_end']),
                event_type=EventType.objects.get(type_name='Lecture'))
            
        return redirect(reverse('event:change_list'))