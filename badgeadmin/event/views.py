from django.shortcuts import render, redirect
from django.urls import reverse
from gamification.models import Event, EventType
from django.utils import timezone
import mittuib
from gamification.admin import EventAdmin
from gamification.models import Event
from sites import gamification_site
from gamification.gamification_changelist import GamificationChangeList
from django.contrib.admin.options import IncorrectLookupParameters
import json
from django.utils.dateparse import parse_datetime


# Create your views here.
def change_list(request):
    model_admin = EventAdmin(Event, gamification_site)
    try:
        cl = GamificationChangeList(
            request, Event,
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
    title = "Select event to change"
    
    context = {
        "is_popup": is_popup,
        "is_nav_sidebar_enabled": True,
        "title": title,
        "cl": cl,
        "opts": Event._meta,
        }
    context.update(gamification_site.each_context(request))
    return render(request, "event/change_list.html", context)

def add(request):
    return render(request, "event/add.html")

def edit(request):
    return render(request, "event/add.html")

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
            print(data_str)
            json_str = data_str.replace("'", '"')
            print(json_str)
            data = json.loads(json_str)
            Event.objects.get_or_create(
                event_name=data['event_name'], 
                event_start=parse_datetime(data['event_start']), 
                event_end=parse_datetime(data['event_end']),
                event_type=EventType.objects.get(type_name='Lecture'))

            # event_name = data[1]
            # event_start = data[2].strip()
            # event_end = data[3]
            # Event.objects.get_or_create(event_name=event_name, event_start=event_start, event_end=event_end, event_type=EventType.objects.get_or_create(type_name='Lecture'))

        return redirect(reverse('event:change_list'))

def importing(request):
    return render(request, "event/add.html", {})