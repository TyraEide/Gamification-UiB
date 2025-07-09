from .apps import QuestionnaireConfig
from django.urls import path
from . import views

app_name = QuestionnaireConfig.name

urlpatterns = [
    path("send/", views.send_questionnaire, name="send")
]