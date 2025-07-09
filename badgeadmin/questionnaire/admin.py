from django.contrib import admin, messages
from django.utils.translation import ngettext
from .models import (
    AnswerType,
    Answer,
    Question
)

# Register your models here.
class QuestionAdmin(admin.ModelAdmin):
    list_display = ["question_description", "answer_type", "included"]
    search_fields = ["question_description"]
    list_filter = ["answer_type__type_name", "included"]
    actions = ["make_included", "make_excluded"]
    
    @admin.action(description="Mark selected question as included")
    def make_included(self, request, queryset):
        updated = queryset.update(included=True)
        self.message_user(
            request,
            ngettext(
                "%d question was successfully marked as included.",
                "%d questions where successfully marked as included.",
                updated,
            )
            % updated,
            messages.SUCCESS,
        )

    @admin.action(description="Mark selected question as excluded")
    def make_excluded(self, request, queryset):
        updated = queryset.update(included=False)
        self.message_user(
            request,
            ngettext(
                "%d question was successfully marked as excluded.",
                "%d questions where successfully marked as excluded.",
                updated,
            )
            % updated,
            messages.SUCCESS,
        )

class AnswerAdmin(admin.ModelAdmin):
    list_display = ["question", "answer", "student", "timestamp"]
    search_fields = ["question", "answer", "student", "timestamp"]

admin.site.register(AnswerType)
admin.site.register(Answer, AnswerAdmin)
admin.site.register(Question, QuestionAdmin)