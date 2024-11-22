from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from sites import gamification_site
import mittuib


# Create your views here.
@login_required
def index(request):
    context = {
        "title": "Home",
        "app_list": gamification_site.get_app_list(request)
    }
    
    context.update(gamification_site.each_context(request))

    return render(request, "gamification/index.html", context)

@login_required
def register_donetask(request):
    mittuib.register_donetask()
    return redirect(reverse('index'))

def access_denied(request):
    context = {
        "title": "Access Denied"
    }
    return render(request, "gamification/access_denied.html", context)