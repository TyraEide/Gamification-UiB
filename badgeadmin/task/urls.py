from django.urls import path
from . import views

app_name = "task"

urlpatterns = [
    path("", views.change_list, name="change_list"),
    path("add/", views.add, name="add"),
    path("edit/", views.edit, name="edit"),
    path("import/", views.import_tasks, name="import"),
]