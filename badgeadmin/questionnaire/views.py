from django.shortcuts import redirect
from django.urls import reverse
from .apps import QuestionnaireConfig
import discord

app_name = QuestionnaireConfig.name

# Create your views here.
def send_questionnaire(request):
    discord.send_questionnaire()
    return redirect("index")