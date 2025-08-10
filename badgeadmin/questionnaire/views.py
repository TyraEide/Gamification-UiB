from django.shortcuts import redirect
from django.urls import reverse
from .apps import QuestionnaireConfig
import discord
from questionnaire.models import Survey
from django.utils import timezone

app_name = QuestionnaireConfig.name

# Create your views here.
def send_survey(request):
    # Send surveys as scheduled
    surveys = Survey.objects.filter(scheduled_at__lte=timezone.now(), sent=False)
    for survey in surveys:
        discord.send_questionnaire()
    return redirect("index")