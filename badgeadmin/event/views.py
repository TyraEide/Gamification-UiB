from django.shortcuts import render
from gamification.models import Event
from django.utils import timezone
import mittuib
from gamification.admin import EventAdmin
from gamification.models import Event
from sites import gamification_site
from gamification.gamification_changelist import GamificationChangeList
from django.contrib.admin.options import IncorrectLookupParameters


# Create your views here.
def index(request):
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
            model_admin.sortable_by, ''
        )
        cl.formset = None
    except IncorrectLookupParameters:
        cl = None
    is_popup = '_popup' in request.GET
    title = "Event"
    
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
    events = mittuib.import_events()
    content = [{"event_name": event["event_name"], "event_start": event["event_start"], "event_end": event["event_end"]} for event in events]
    is_popup = '_popup' in request.GET
    title = "Import events from MittUiB"
    context = {
        "is_popup": is_popup,
        "title": title,
        }
    context.update(gamification_site.each_context(request))
    return render(request, "event/import.html", context)