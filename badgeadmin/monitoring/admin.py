from django.contrib import admin
from .models import DiscordMessage

# Register your models here.
class DiscordMessageAdmin(admin.ModelAdmin):
    list_display = ["student", "timestamp"]
    search_fields = ["student__user__username"]

admin.site.register(DiscordMessage, DiscordMessageAdmin)