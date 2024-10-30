from django.urls import path
from . import views

app_name = "student"

urlpatterns = [
    path('', views.change_list, name="change_list"),
    path('add/', views.add, name="add"),
    path('edit/', views.edit, name="edit"),
]