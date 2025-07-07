from django.contrib import admin
from .models import (
    AnswerType,
    Answer,
    Question
)

# Register your models here.
class QuestionAdmin(admin.ModelAdmin):
    list_display = ["question_description", "answer_type", "excluded"]
    search_fields = ["question_description"]
    list_filter = ["answer_type__type_name", "excluded"]


admin.site.register(AnswerType)
admin.site.register(Answer)
admin.site.register(Question, QuestionAdmin)