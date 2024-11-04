from django.urls import path
from . import views

app_name = "studentid"

urlpatterns = [
    path('', views.change_list, name="change_list"),
    path('add/', views.add, name="add"),
    path('add/import/', views.import_studentids, name="import"),
    path('edit/', views.edit, name="edit"),
]