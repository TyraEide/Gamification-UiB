from django.contrib.admin import SimpleListFilter, BooleanFieldListFilter
from django.utils import timezone
from gamification.models import EventType

# Filters HasAttendedFilter, HasBadgeFilter and DoneTaskFilter was implemented with help from Microsoft Copilot
class HasAttendedFilter(SimpleListFilter):
    title = "By attendance"
    parameter_name = "has_attended"

    def lookups(self, request, model_admin):
        return (
            ("yes", "Yes"),
            ("no", "No"),
        )
    
    def queryset(self, request, queryset):
        value = self.value()
        if value == "yes":
            return queryset.filter(has_attended=True)
        elif value == "no":
            return queryset.filter(has_attended=False)
        return queryset

class DoneTaskFilter(SimpleListFilter):
    title = "completion"
    parameter_name = "done_task"

    def lookups(self, request, model_admin):
        return (
            ("yes", "Yes"),
            ("no", "No"),
        )
    
    def queryset(self, request, queryset):
        value = self.value()
        if value == "yes":
            return queryset.filter(done_task=True)
        elif value == "no":
            return queryset.filter(done_task=False)
        return queryset
    
class HasBadgeFilter(SimpleListFilter):
    title = "achievement"
    parameter_name = "has_badge"

    def lookups(self, request, model_admin):
        return (
            ("yes", "Yes"),
            ("no", "No"),
        )
    
    def queryset(self, request, queryset):
        value = self.value()
        if value == "yes":
            return queryset.filter(has_badge=True)
        elif value == "no":
            return queryset.filter(has_badge=False)
        return queryset
    
class EventTypeFilter(SimpleListFilter):
    title = "By event type"
    parameter_name = "event_type"

    def lookups(self, request, model_admin):
        return (
            (str(et.pk), et.type_name) for et in EventType.objects.all()
        )
    
    def queryset(self, request, queryset):
        value = self.value()
        if value:
            return queryset.filter(event_type__pk=value)
        return queryset

class UpcomingEventFilter(SimpleListFilter):
    title = "Show passed events"
    parameter_name = "passed"

    def __str__(self):
        return self.title

    def __init__(self, request, params, model, model_admin):
        super().__init__(request, params, model, model_admin)
        if self.parameter_name not in self.used_parameters:
            self.used_parameters[self.parameter_name] = "no"

    def lookups(self, request, model_admin):
        return (
            ("yes", "Yes"),
            ("no", "No"),
        )
    
    def queryset(self, request, queryset):
        value = self.value() 
        if value == "yes":
            return queryset
        elif value == "no":
            return queryset.filter(is_upcoming=True)
        return queryset