from django.urls import path
from . import views

app_name = "badge"

urlpatterns = [
    path("", views.change_list, name="change_list"),
    path("register_hasbadge/", views.register_hasbadge, name="award"),
    path("add/", views.add, name="add"),
    path("edit/", views.edit, name="edit"),
]