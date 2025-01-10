from dashboard import views
from django.urls import path

urlpatterns = [
    path("", views.index, name="index"),
    path("verification/", views.verify_user, name="verification"),
]