from django.urls import path
from . import views

app_name = "gamification"

urlpatterns = [
    path("", views.app_index, name="app_index"),
    path("<str:model_name>/", views.change_list, name="change_list"),
    path("<str:model_name>/add/", views.add, name="add"),
    path("<str:model_name>/<str:pk>/change/", views.change, name="change"),
    path('register_donetask', views.register_donetask, name="register_donetask"),
    path('access_denied', views.access_denied, name="access_denied")
]