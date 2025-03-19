from django.contrib import admin
from .models import Feedback

# Register your models here.
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ["message"]
    search_fields = ["message"]

admin.site.register(Feedback, FeedbackAdmin)