from django.urls import path
from . import views

app_name = "gamification"

urlpatterns = [
    path("", views.app_index, name="app_index"),
    path("event/import/", views.import_events, name="import_event"),
    path("event/register_attendance/<str:token>", views.register_attendance, name="register_attendance"),
    path("event/<str:pk>/qr-code/", views.generate_qrcode, name="generate_qrcode"),
    path("task/import/", views.import_task, name="import_task"),
    path("studentid/import/", views.import_studentid, name="import_studentid"),
    path("staffid/import/", views.import_staffid, name="import_staffid"),
    path("register_donetask/", views.register_donetask, name="register_donetask"),
    path("register_hasbadge/", views.register_hasbadge, name="register_hasbadge"),
    path("share_leaderboard/", views.share_leaderboard, name="share_leaderboard"),
    path("get_model_objects/<str:model_name>", views.get_model_objects, name="get_model_objects"),
    path("alert_students/", views.alert_students, name="alert_students"),
    path("<str:model_name>/", views.changelist, name="changelist"),
    path("<str:model_name>/add/", views.add, name="add"),
    path("<str:model_name>/<str:pk>/change/", views.change, name="change"),
    path("<str:model_name>/<str:pk>/history/", views.history, name="history"),
    path("<str:model_name>/<str:pk>/delete/", views.delete, name="delete"),
    path("student/summarize_points/", views.summarize_points, name="summarize_points"),
    path("student/summarize_points/<str:pk>/", views.summarize_student, name="summarize_student"),
    path("student/recalculate_points/", views.recalculate_points, name="recalculate_points"),
]