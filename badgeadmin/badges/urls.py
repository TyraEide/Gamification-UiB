from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("<int:badge_id>/", views.detail, name="detail"),
    path("award_badges/", views.award, name="award"),
    # path("award_1/", views.award1, name="award"),
    # path("award_2/", views.award2, name="award"),
]