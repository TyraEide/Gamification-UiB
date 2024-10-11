from django.urls import path
from . import views

app_name = "events"

urlpatterns = [
    path("", views.index, name="index"),
    path("<int:event_id>/", views.detail, name="detail"),
    path("add/", views.add, name="add"),
    path("add/import/", views.import_events, name="import")
]