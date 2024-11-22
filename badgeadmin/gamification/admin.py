from django.contrib import admin
from django.db.models.query import QuerySet
from django.http import HttpRequest
from django.template.response import TemplateResponse
from sites import gamification_site
from .models import Badge, StudentID, Student, HasBadge, Task, DoneTask, EventType, HasAttended, Event

class BadgeAdmin(admin.ModelAdmin):
    list_display = ['badge_name', 'badge_points']
    search_fields = ['badge_name']

class TaskAdmin(admin.ModelAdmin):
    list_display = ['task_name']
    search_fields = ['task_name']

class EventAdmin(admin.ModelAdmin):
    list_display = ['event_name', 'event_type', 'event_start', 'event_end']
    search_fields = ['event_name', 'event_type__type_name']
    list_filter = ['event_type']

class StudentAdmin(admin.ModelAdmin):
    list_display = ['student_id', 'student_discord_id', 'student_total_points']
    search_fields = ['student_id__sid', 'student_discord_id']

class StudentIDAdmin(admin.ModelAdmin):
    list_display = ['sid', 'mittuib_id']
    search_fields = ['sid']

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