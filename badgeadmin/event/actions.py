from django.contrib import admin

def import_event(modeladmin, request, queryset):
    for obj in queryset:
        print("hello")
import_event.short_description = "Import selected events to database"