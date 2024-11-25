from typing import Any
from django.contrib import admin
from django.contrib.admin.views.main import ChangeList
from django.template.response import TemplateResponse
from .changelist import GamificationChangeList
from django.http import HttpRequest
from sites import gamification_site
from .models import Badge, StudentID, Student, HasBadge, Task, DoneTask, EventType, HasAttended, Event

class GamificationAdmin(admin.ModelAdmin):
    change_list_template = ["gamification/change_list.html"]

    def get_changelist(self, request: HttpRequest, **kwargs: Any) -> type[ChangeList]:
        if ("admin" in request.path):
            self.change_list_template = None
            return ChangeList
        return GamificationChangeList

class BadgeAdmin(GamificationAdmin):
    list_display = ["badge_name", "badge_points"]
    search_fields = ["badge_name"]

class TaskAdmin(GamificationAdmin):
    list_display = ["task_name"]
    search_fields = ["task_name"]

    def changelist_view(self, request: HttpRequest, extra_context: dict[str, str] | None = ...) -> TemplateResponse:
        extra_context = {
            "has_import_permission": request.user.has_perm("import")
        }
        return super().changelist_view(request, extra_context)

class EventAdmin(GamificationAdmin):
    list_display = ["event_name", "event_type", "event_start", "event_end"]
    search_fields = ["event_name", "event_type__type_name"]
    list_filter = ["event_type"]
    
    def changelist_view(self, request: HttpRequest, extra_context: dict[str, str] | None = ...) -> TemplateResponse:
        extra_context = {
            "has_import_permission": request.user.has_perm("import")
        }
        return super().changelist_view(request, extra_context)

class StudentAdmin(GamificationAdmin):
    list_display = ["student_id", "student_discord_id", "student_total_points"]
    search_fields = ["student_id__sid", "student_discord_id"]

class StudentIDAdmin(GamificationAdmin):
    list_display = ["sid", "mittuib_id"]
    search_fields = ["sid"]

    def changelist_view(self, request: HttpRequest, extra_context: dict[str, str] | None = ...) -> TemplateResponse:
        extra_context = {
            "has_import_permission": request.user.has_perm("import")
        }
        return super().changelist_view(request, extra_context)


# Register your models here.
admin.site.register(Badge, BadgeAdmin)
admin.site.register(Task)
admin.site.register(StudentID, StudentIDAdmin)
admin.site.register(Student, StudentAdmin)
admin.site.register(HasBadge)
admin.site.register(DoneTask)
admin.site.register(EventType)
admin.site.register(HasAttended)
admin.site.register(Event, EventAdmin)

gamification_site.register(Badge, BadgeAdmin)
gamification_site.register(Task, TaskAdmin)
gamification_site.register(Event, EventAdmin)
gamification_site.register(Student, StudentAdmin)
gamification_site.register(StudentID, StudentIDAdmin)