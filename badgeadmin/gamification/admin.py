from django.contrib import admin
from django.db.models.query import QuerySet
from django.http import HttpRequest
from django.template.response import TemplateResponse
from sites import gamification_site
from .models import Badge, Student, HasBadge, Task, DoneTask, EventType, HasAttended, Event

# Register your models here.
admin.site.register(Badge)
admin.site.register(Task)
admin.site.register(Student)
admin.site.register(HasBadge)
admin.site.register(DoneTask)
admin.site.register(EventType)
admin.site.register(HasAttended)
admin.site.register(Event)

class BadgeAdmin(admin.ModelAdmin):
    list_display = ['badge_name', 'badge_points']
    search_fields = ['badge_name']

    def url_for_result(self, result):
        return ""
    
class TaskAdmin(admin.ModelAdmin):
    list_display = ['task_name']
    search_fields = ['task_name']

class EventAdmin(admin.ModelAdmin):
    list_display = ['event_name', 'event_type', 'event_start', 'event_end']
    search_fields = ['event_name', 'event_type']
    list_filter = ['event_type']

gamification_site.register(Badge, BadgeAdmin)
gamification_site.register(Task, TaskAdmin)
gamification_site.register(Event, EventAdmin)