from django.shortcuts import render, get_object_or_404
from django.template import loader
from django.http import HttpResponse, Http404
from .models import Badge

# Create your views here.
def index(request):
    ordered_badge_list = Badge.objects.order_by("description_text")
    context = {"ordered_badge_list": ordered_badge_list}
    return render(request, "badges/index.html", context)

def detail(request, badge_id):
    badge = get_object_or_404(Badge, pk=badge_id)
    return render(request, "badges/detail.html", {"badge": badge})