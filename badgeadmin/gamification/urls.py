from django.urls import path
from . import views

app_name = "gamification"

urlpatterns = [
    path("", views.app_index, name="app_index"),
    path('register_donetask', views.register_donetask, name="register_donetask"),
    path('access_denied', views.access_denied, name="access_denied")
]