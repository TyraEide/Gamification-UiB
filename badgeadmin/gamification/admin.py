from typing import Any
from django.contrib import admin, messages
from django.contrib.admin.templatetags.admin_urls import add_preserved_filters
from django.template.response import TemplateResponse
from django.utils.html import format_html
from django.urls import reverse
from django.http import HttpResponseRedirect
from .changelist import GamificationChangeList
from django.http import HttpRequest
from sites import gamification_site
from .models import (
    Badge, 
    StudentID, 
    Student, 
    HasBadge, 
    Task, 
    DoneTask, 
    EventType, 
    HasAttended, 
    Event, 
    StaffID, 
    StaffRole
    )

from urllib.parse import quote as urlquote
from django.utils.translation import gettext as _

#------------------- GAMIFICATION SITE ADMINS ------------------------
class GamificationAdmin(admin.ModelAdmin):
    change_list_template = "gamification/change_list.html"
    change_form_template = "gamification/change_form.html"
    object_history_template = "gamification/object_history.html"
    delete_confirmation_template = "gamification/delete_confirmation.html"
    delete_selected_confirmation_template = "gamification/delete_selected_confirmation.html"
    
    def get_changelist(self, request, **kwargs):
        return GamificationChangeList

    def response_change(self, request, obj):
        opts = self.opts
        preserved_filters = self.get_preserved_filters(request)
        preserved_qsl = self._get_preserved_qsl(request, preserved_filters)
        msg_dict = {
            "name": opts.verbose_name,
            "obj": format_html('<a href="{}">{}</a>', urlquote(request.path), obj),
        }
        if "_addanother" in request.POST:
            msg = format_html(
                _(
                    "The {name} “{obj}” was changed successfully. You may add another "
                    "{name} below."
                ),
                **msg_dict,
            )
            self.message_user(request, msg, messages.SUCCESS)
            redirect_url = reverse(
                "%s:add" % opts.app_label,
                kwargs={"model_name": opts.model_name},
                current_app=self.admin_site.name,
            )
            redirect_url = add_preserved_filters(
                {
                    "preserved_filters": preserved_filters,
                    "preserved_qsl": preserved_qsl,
                    "opts": opts,
                },
                redirect_url,
            )
            return HttpResponseRedirect(redirect_url)
        return super().response_change(request, obj)
    
    def _response_post_save(self, request, obj):
        if self.has_view_permission(request) or self.has_add_permission(request):
            post_url = reverse(
                "%s:changelist" % self.opts.app_label,
                kwargs={"model_name": self.opts.model_name},
                current_app=self.admin_site.name,
            )
            preserved_filters = self.get_preserved_filters(request)
            post_url = add_preserved_filters(
                {"preserved_filters": preserved_filters, "opts": self.opts}, post_url
            )
        else:
            post_url = reverse("index", current_app=self.admin_site.name)
        return HttpResponseRedirect(post_url)

class BadgeAdmin(GamificationAdmin):
    list_display = ["badge_name", "badge_description", "badge_points"]
    search_fields = ["badge_name", "badge_description"]

class TaskAdmin(GamificationAdmin):
    list_display = ["task_name", "task_deadline"]
    search_fields = ["task_name", "task_deadline"]

    def changelist_view(self, request: HttpRequest, extra_context: dict[str, str] | None = ...) -> TemplateResponse:
        extra_context = {
            "has_import_permission": request.user.has_perm("gamification.import_task")
        }
        return super().changelist_view(request, extra_context)

class EventAdmin(GamificationAdmin):
    change_list_template = "event/change_list.html"
    list_display = ["event_name", "event_type", "get_event_points", "event_start", "event_end"]
    search_fields = ["event_name", "event_type__type_name"]
    list_filter = ["event_type"]

    def get_event_points(self, obj):
        return obj.event_type.type_points
    get_event_points.short_description = "event points"

    
    def changelist_view(self, request: HttpRequest, extra_context: dict[str, str] | None = ...) -> TemplateResponse:
        extra_context = {
            "has_import_permission": request.user.has_perm("gamification.import_event"),
            "has_qr_code_permission": request.user.has_perm("gamification.create_qr_code_for_event"),
            "pk": "",
        }
        return super().changelist_view(request, extra_context)
    
class EventTypeAdmin(GamificationAdmin):
    list_display = ["type_name", "type_points"]
    search_fields = ["type_name", "type_points"]

class StudentAdmin(GamificationAdmin):
    list_display = ["student_id", "user", "student_discord_id", "student_total_points", "last_message_time"]
    search_fields = ["student_id__sid", "user__username", "student_discord_id"]

class StudentIDAdmin(GamificationAdmin):
    list_display = ["sid", "mittuib_id"]
    search_fields = ["sid"]

    def changelist_view(self, request: HttpRequest, extra_context: dict[str, str] | None = ...) -> TemplateResponse:
        extra_context = {
            "has_import_permission": request.user.has_perm("gamification.import_studentid")
        }
        return super().changelist_view(request, extra_context)

class StaffIDAdmin(GamificationAdmin):
    list_display = ["sid", "role"]
    search_fields = ["sid", "role__role"]

    def changelist_view(self, request: HttpRequest, extra_context: dict[str, str] | None = ...) -> TemplateResponse:
        extra_context = {
            "has_import_permission": request.user.has_perm("gamification.import_staffid")
        }
        return super().changelist_view(request, extra_context)
    
class HasBadgeAdmin(GamificationAdmin):
    list_display = ["student", "badge"]
    search_fields = ["student__user__username", "badge__badge_name"]

class DoneTaskAdmin(GamificationAdmin):
    list_display = ["student", "task", "score"]
    search_fields = ["task__task_name", "student__user__username"]

class HasAttendedAdmin(GamificationAdmin):
    list_display = ["student", "event", "timestamp"]
    search_fields = ["student__user__username", "event__event_name"]

gamification_site.register(Badge, BadgeAdmin)
gamification_site.register(Task, TaskAdmin)
gamification_site.register(Event, EventAdmin)
gamification_site.register(EventType, EventTypeAdmin)
gamification_site.register(Student, StudentAdmin)
gamification_site.register(StudentID, StudentIDAdmin)
gamification_site.register(StaffRole, GamificationAdmin)
gamification_site.register(StaffID, StaffIDAdmin)
gamification_site.register(DoneTask, DoneTaskAdmin)
gamification_site.register(HasAttended, HasAttendedAdmin)
gamification_site.register(HasBadge, HasBadgeAdmin)

#---------------------ADMIN SITE ADMINS-----------------------------

class BadgeAdmin(admin.ModelAdmin):
    list_display = ["badge_name", "badge_description", "badge_points"]
    search_fields = ["badge_name", "badge_description"]

class TaskAdmin(admin.ModelAdmin):
    list_display = ["task_name", "task_deadline"]
    search_fields = ["task_name", "task_deadline"]

class EventAdmin(admin.ModelAdmin):
    change_list_template = "event/change_list.html"
    list_display = ["event_name", "event_type", "get_event_points", "event_start", "event_end"]
    search_fields = ["event_name", "event_type__type_name"]
    list_filter = ["event_type"]

    def get_event_points(self, obj):
        return obj.event_type.type_points
    get_event_points.short_description = "event points"

class EventTypeAdmin(admin.ModelAdmin):
    list_display = ["type_name", "type_points"]
    search_fields = ["type_name", "type_points"]

class StudentAdmin(admin.ModelAdmin):
    list_display = ["student_id", "user", "student_discord_id", "student_total_points", "last_message_time"]
    search_fields = ["student_id__sid", "user__username", "student_discord_id"]

class StudentIDAdmin(admin.ModelAdmin):
    list_display = ["sid", "mittuib_id"]
    search_fields = ["sid"]

class StaffIDAdmin(admin.ModelAdmin):
    list_display = ["sid", "role"]
    search_fields = ["sid", "role__role"]
    
class HasBadgeAdmin(admin.ModelAdmin):
    list_display = ["student", "badge"]
    search_fields = ["student__user__username", "badge__badge_name"]

class DoneTaskAdmin(admin.ModelAdmin):
    list_display = ["student", "task", "score"]
    search_fields = ["task__task_name", "student__user__username"]

class HasAttendedAdmin(admin.ModelAdmin):
    list_display = ["student", "event", "timestamp"]
    search_fields = ["student__user__username", "event__event_name"]

admin.site.register(Badge, BadgeAdmin)
admin.site.register(Task, TaskAdmin)
admin.site.register(StudentID, StudentIDAdmin)
admin.site.register(Student, StudentAdmin)
admin.site.register(HasBadge, HasBadgeAdmin)
admin.site.register(DoneTask, DoneTaskAdmin)
admin.site.register(EventType, EventTypeAdmin)
admin.site.register(HasAttended, HasAttendedAdmin)
admin.site.register(Event, EventAdmin)
admin.site.register(StaffRole)
admin.site.register(StaffID, StaffIDAdmin)