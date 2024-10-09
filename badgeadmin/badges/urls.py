from django.urls import path
from . import views

app_name = "badges"

urlpatterns = [
    path("", views.index, name="index"),
    path("<int:badge_id>/", views.detail, name="detail"),
    path("award_badges/", views.award, name="award"),
    path("register_students/", views.register_students, name="script"),
    path("register_taskdone/", views.register_donetask, name="script"),
    path("add/", views.add, name="add")
]