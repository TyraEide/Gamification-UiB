from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.apps import apps
import mittuib
from sites import gamification_site

# Create your views here.
@login_required
def app_index(request):
    return gamification_site.app_index(request, "gamification")

@login_required
def change_list(request, model_name: str):
    model = apps.get_model("gamification", model_name)
    admin_class = gamification_site._registry.get(model)

    return admin_class.changelist_view(request)
    

@login_required
def register_donetask(request):
    mittuib.register_donetask()
    return redirect(reverse('index'))

def access_denied(request):
    context = {
        "title": "Access Denied"
    }
    return render(request, "gamification/access_denied.html", context)