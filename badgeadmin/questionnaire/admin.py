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

class AnswerAdmin(admin.ModelAdmin):
    list_display = ["question", "answer", "student", "timestamp"]
    search_fields = ["question", "answer", "student", "timestamp"]

admin.site.register(AnswerType)
admin.site.register(Answer, AnswerAdmin)
admin.site.register(Question, QuestionAdmin)