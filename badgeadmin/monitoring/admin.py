from django.contrib import admin
from .models import DiscordMessage, PageAccess
from django.contrib.auth.models import Group, User
from django.db.models import Case, When, Value, BooleanField, OuterRef, Exists

# Register your models here.
class DiscordMessageAdmin(admin.ModelAdmin):
    list_display = ["student", "timestamp", "character_count", "gave_point"]
    search_fields = ["student__user__username"]
    list_filter = ["gave_point"]



class PageAccessAdmin(admin.ModelAdmin):
    list_display = ["student", "page", "timestamp"]
    search_fields = ["student__user__username"]
    list_filter = ["page"]

admin.site.register(DiscordMessage, DiscordMessageAdmin)
admin.site.register(PageAccess, PageAccessAdmin)