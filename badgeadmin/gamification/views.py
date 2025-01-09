from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib.auth.decorators import login_required
import mittuib


# Create your views here.

@login_required
def register_donetask(request):
    mittuib.register_donetask()
    return redirect(reverse('index'))

def access_denied(request):
    context = {
        "title": "Access Denied"
    }
    return render(request, "gamification/access_denied.html", context)