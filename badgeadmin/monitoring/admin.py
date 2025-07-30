from django.contrib import admin
from .models import DiscordMessage

# Register your models here.
class DiscordMessageAdmin(admin.ModelAdmin):
    list_display = ["student_id", "timestamp"]
    search_fields = ["student_id__sid"]

admin.site.register(DiscordMessage, DiscordMessageAdmin)