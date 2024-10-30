from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name="index"),
    path('register_donetask', views.register_donetask, name="register_donetask"),
]