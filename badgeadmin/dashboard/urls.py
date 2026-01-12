from dashboard import views
from django.urls import path

urlpatterns = [
    path("", views.index, name="index"),
    path("verification/", views.verify_user, name="verification"),
    path("submit_feedback/", views.submit_feedback, name="submit_feedback"),
    path("access_denied/", views.access_denied, name="access_denied"),
    path("leaderboard/", views.leaderboard, name="leaderboard"),
    path("user_agreement", views.user_agreement, name="user_agreement"),
]