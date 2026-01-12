from typing import Any
from django.contrib import admin, messages
from django.contrib.admin.templatetags.admin_urls import add_preserved_filters
from django.db.models import Case, When, Value, BooleanField
from django.template.response import TemplateResponse
from django.utils.html import format_html
from django.utils import timezone
from django.urls import reverse
from django.http import HttpResponseRedirect, HttpRequest
from .changelist import GamificationChangeList
from .filters import HasAttendedFilter, DoneTaskFilter, HasBadgeFilter, UpcomingEventFilter, EventTypeFilter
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
    StaffRole,
    Setting,
    SettingPermission
    )

from urllib.parse import quote as urlquote
from django.utils.translation import gettext as _
from django.contrib.admin.options import IS_POPUP_VAR
import json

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
    
    def response_delete(self, request, obj_display, obj_id):
        self.message_user(
            request,
            _("The %(name)s “%(obj)s” was deleted successfully.")
            % {
                "name": self.opts.verbose_name,
                "obj": obj_display,
            },
            messages.SUCCESS,
        )

        if self.has_change_permission(request, None):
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
    search_fields = ["badge_name", "badge_description"]
    ordering = ["badge_ordering"]

    def get_has_badge(self, obj):
        return obj.has_badge
    get_has_badge.short_description = "has badge"
    get_has_badge.boolean = True

    def get_list_display(self, request):
        list_display = ["badge_name", "badge_description"]
        if (Student.objects.filter(user=request.user).exists()):
            if Setting.objects.get(name="points").on:
                list_display.append("badge_points")
            list_display.append("get_has_badge")
            
        if (request.user.groups.filter(name__in = ["Teacher", "Ta"])):
            list_display.append("badge_points")
            list_display.append("badge_ordering")
        return list_display
    
    def get_list_filter(self, request):
        list_filter = []
        if (Student.objects.filter(user=request.user).exists()):
            list_filter.append(HasBadgeFilter)
        return list_filter
    
    def get_fields(self, request, obj = ...):
        fields = super().get_fields(request, obj)
        if (request.user.groups.filter(name="Student").exists()):
            fields.remove("badge_req_code")
            fields.remove("badge_ordering")
            if not Setting.objects.get(name="points").on:
                fields.remove("badge_points")
        return fields

    # Generated by Microsoft Copilot
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        student = student = Student.objects.filter(user=request.user).first()
        if (student):
            has_badge_ids = HasBadge.objects.filter(student=student).values_list("badge_id", flat=True)
            qs = qs.annotate(has_badge=Case(
                When(id__in=has_badge_ids, then=Value(True)),
                default=Value(False),
                output_field=BooleanField())
            )

        return qs

class TaskAdmin(GamificationAdmin):
    search_fields = ["task_name", "task_deadline"]

    def get_done_task(self, obj):
        return obj.done_task
    get_done_task.short_description = "done task"
    get_done_task.boolean = True

    def get_list_display(self, request):
        list_display = ["task_name", "task_deadline"]
        if (Student.objects.filter(user=request.user).exists()):
            list_display.append("get_done_task")
        return list_display
    
    def get_list_filter(self, request):
        list_filter = []
        if (Student.objects.filter(user=request.user).exists()):
            list_filter.append(DoneTaskFilter)
        return list_filter
    
    # Generated by Microsoft Copilot
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        student = Student.objects.filter(user=request.user).first()
        if (student):
            done_task_ids = DoneTask.objects.filter(student=student).values_list("task_id", flat=True)
            qs = qs.annotate(done_task=Case(
                When(id__in=done_task_ids, then=Value(True)),
                default=Value(False),
                output_field=BooleanField()
            ))
        return qs

    def changelist_view(self, request: HttpRequest, extra_context: dict[str, str] | None = ...) -> TemplateResponse:
        extra_context = {
            "has_import_permission": request.user.has_perm("gamification.import_task")
        }
        return super().changelist_view(request, extra_context)

class EventAdmin(GamificationAdmin):
    change_list_template = "event/change_list.html"
    search_fields = ["event_name", "event_type__type_name"]
    ordering = ["event_start", "pk"]

    def get_event_points(self, obj):
        return obj.event_type.type_points
    get_event_points.short_description = "event points"

    def get_has_attended(self, obj):
        return obj.has_attended
    get_has_attended.short_description = "has attended"
    get_has_attended.boolean = True
    get_has_attended.admin_order_field = "has_attended"

    def get_is_upcoming(self, obj):
        return obj.is_upcoming
    get_is_upcoming.short_description = "is upcoming"
    get_is_upcoming.boolean = True
    get_is_upcoming.admin_order_field = "is_upcoming"

    def get_list_display(self, request):
        list_display = ["event_name", "event_type", "event_start", "event_end"]
        if (Student.objects.filter(user=request.user).exists()):
            if Setting.objects.get(name="points").on:
                list_display.append("get_event_points")
            list_display.append("get_has_attended")
        if (request.user.groups.filter(name__in = ["Teacher", "Ta"])):
            list_display.append("get_event_points")
        return list_display
    
    def get_list_filter(self, request):
        list_filter = [EventTypeFilter, UpcomingEventFilter]
        if (Student.objects.filter(user=request.user).exists()):
            list_filter.append(HasAttendedFilter)
        return list_filter

    # Generated partially by Microsoft Copilot
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        
        # Student has attended events
        student = student = Student.objects.filter(user=request.user).first()
        if (student):
            attended_event_ids = HasAttended.objects.filter(student=student).values_list("event_id", flat=True)
            qs = qs.annotate(has_attended=Case(
                When(id__in=attended_event_ids, then=Value(True)),
                default=Value(False),
                output_field=BooleanField()
            ))
        # Upcoming events
        upcoming_event_ids = Event.objects.filter(event_end__gte=timezone.now()).values_list("id", flat=True)
        qs = qs.annotate(is_upcoming=Case(
            When(id__in=upcoming_event_ids, then=Value(True)),
            default=Value(False),
            output_field=BooleanField()
        ))

        return qs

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

    def changelist_view(self, request, extra_context = None):
        extra_context = {
            "has_summarize_permission": request.user.is_staff,
        }
        return super().changelist_view(request, extra_context)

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

class SettingAdmin(GamificationAdmin):
    search_fields = ["name", "description"]
    list_display = ["name", "description", "on"]
    list_filter = ["on"]
    readonly_fields = ["name", "description"]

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
gamification_site.register(Setting, SettingAdmin)

#---------------------ADMIN SITE ADMINS-----------------------------

class BadgeAdmin(admin.ModelAdmin):
    list_display = ["badge_name", "badge_description", "badge_points"]
    search_fields = ["badge_name", "badge_description"]

class TaskAdmin(admin.ModelAdmin):
    list_display = ["task_name", "task_deadline"]
    search_fields = ["task_name", "task_deadline"]

class EventAdmin(admin.ModelAdmin):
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


class SettingAdmin(admin.ModelAdmin):
    search_fields = ["name", "description"]
    list_display = ["name", "description", "on"]
    list_filter = ["on"]
    readonly_fields = ["name", "description"]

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
admin.site.register(Setting, SettingAdmin) # TODO: Make protected settings page later to disallow admin from adding and deleting settings on the page?
admin.site.register(SettingPermission) # TODO: Remove later