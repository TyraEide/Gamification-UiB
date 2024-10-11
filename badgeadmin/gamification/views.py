from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.contrib import messages
from django.urls import reverse

# Create your views here.
@login_required
def index(request):
    return render(request, "index.html", {"has_permission": True})

def auth(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        next = request.POST.get('next', reverse('index'))
        if form.is_valid():
            username = request.POST.get("username").lower()
            password = request.POST.get("password")
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user=user)
                return redirect(next)
    else:
        form = AuthenticationForm()
        next = request.GET.get('next', reverse('index'))

    if not next:
        next = reverse('index')
    return render(request, "login.html", {"form": form, "next": next})
