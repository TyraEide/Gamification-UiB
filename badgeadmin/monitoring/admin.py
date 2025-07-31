from django.contrib import admin
from .models import DiscordMessage

# Register your models here.
class DiscordMessageAdmin(admin.ModelAdmin):
    list_display = ["student", "timestamp", "character_count", "gave_point"]
    search_fields = ["student__user__username"]
    list_filter = ["gave_point"]

admin.site.register(DiscordMessage, DiscordMessageAdmin)