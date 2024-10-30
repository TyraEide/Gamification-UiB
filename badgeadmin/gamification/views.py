from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from sites import gamification_site


# Create your views here.
@login_required
def index(request):
    has_permission = gamification_site.has_permission(request)
    is_popup = '_popup' in request.GET
    title = "Home"
    app_list = [app for app in gamification_site.get_app_list(request)]

    return render(request, "gamification/index.html", 
                  {"has_permission": has_permission, 
                   "is_popup": is_popup, 
                   "is_nav_sidebar_enabled": False,
                   "title": title,
                   "app_list": app_list})

