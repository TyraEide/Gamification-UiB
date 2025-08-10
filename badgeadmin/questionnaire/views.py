from django.shortcuts import redirect
from django.urls import reverse
from .apps import QuestionnaireConfig
import discord
from questionnaire.models import Survey
from django.utils import timezone
from django.db import transaction

app_name = QuestionnaireConfig.name

# Create your views here.
def send_survey(request):
    # Send surveys as scheduled
    surveys = Survey.objects.filter(scheduled_time__lte=timezone.now(), sent=False)
    for survey in surveys:
        with transaction.atomic():
            discord.send_questionnaire(survey.pk)
            survey.sent = True
            survey.save()
    return redirect("index")