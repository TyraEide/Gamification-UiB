from django.contrib.admin import SimpleListFilter
from django.utils import timezone

# Filters HasAttendedFilter, HasBadgeFilter and DoneTaskFilter was implemented with help from Microsoft Copilot
class HasAttendedFilter(SimpleListFilter):
    title = "attendance"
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
    
class UpcomingEventFilter(SimpleListFilter):
    title = "upcoming"
    parameter_name = "is_upcoming"

    def lookups(self, request, model_admin):
        return (
            ("yes", "Yes"),
            ("no", "No"),
        )
    
    def queryset(self, request, queryset):
        value = self.value() 
        if value == "yes":
            return queryset.filter(event_end__gte=timezone.now())
        elif value == "no":
            return queryset.filter(event_end__lt=timezone.now())
        return queryset