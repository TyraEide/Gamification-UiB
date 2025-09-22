from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.admin.views.decorators import staff_member_required
from django.apps import apps
from django.conf import settings
from django.db import transaction
from django.db.models import Sum, Case, When, Value, IntegerField, Q
from django.core.exceptions import PermissionDenied
from datetime import datetime, timedelta
from gamification.apps import GamificationConfig
import mittuib
import discord
from sites import gamification_site
from .models import Event, EventType, StudentID, Task, Badge, Student, HasBadge, StaffRole, StaffID, HasAttended, DoneTask
from .admin import EventAdmin, TaskAdmin, StudentIDAdmin, StaffIDAdmin, StudentAdmin
from monitoring.models import DiscordMessage
import json
from django.utils.dateparse import parse_datetime
from util import run_select_students, generate_timed_relative_url
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature, BadData
from monitoring.models import PageAccess
from django.utils import timezone


app_name = GamificationConfig.name

# Create your views here.
@login_required
def app_index(request):
    return gamification_site.app_index(request, app_name)

@login_required
def changelist(request, model_name: str):
    model = apps.get_model(app_name, model_name)
    admin_class = gamification_site._registry.get(model)

    # Register page access
    if (model_name == "badge"):
        user = request.user
        student = Student.objects.filter(user=user)
        if (student.exists()):
            PageAccess.objects.create(student=student.first(), page="Badges", timestamp=timezone.now())

    return admin_class.changelist_view(request)
    
@login_required
def add(request, model_name):
    model = apps.get_model(app_name, model_name)
    admin_class = gamification_site._registry.get(model)

    return admin_class.add_view(request)

@login_required
def change(request, model_name, pk):
    model = apps.get_model(app_name, model_name)
    admin_class = gamification_site._registry.get(model)

    return admin_class.change_view(request, pk)

@login_required
def history(request, model_name, pk):
    model = apps.get_model(app_name, model_name)
    admin_class = gamification_site._registry.get(model)

    return admin_class.history_view(request, pk)

@login_required
def delete(request, model_name, pk):
    model = apps.get_model(app_name, model_name)
    admin_class = gamification_site._registry.get(model)

    return admin_class.delete_view(request, pk)

@permission_required("gamification.import_event", raise_exception=True)
@login_required
def import_events(request):
    if request.method == 'GET':
        events = mittuib.import_events()
        items = [
            {
                "event_name": event["event_name"], 
                "event_start": event["event_start"], 
                "event_end": event["event_end"]
            } for event in events]

        context = {
            "title": "Import events from MittUiB",
            "items": items,
            "opts": EventAdmin(Event, gamification_site).opts,
            "has_view_permission": EventAdmin(Event, gamification_site).has_view_permission(request),
            }
        
        context.update(gamification_site.each_context(request))
        return render(request, "gamification/import/import_events.html", context)
    if request.method == 'POST':
        form_data = request.POST.getlist('_selected_action')
        for data_str in form_data:
            json_str = data_str.replace("'", '"')
            data = json.loads(json_str)
            Event.objects.get_or_create(
                event_name=data["event_name"], 
                event_start=parse_datetime(data["event_start"]), 
                event_end=parse_datetime(data["event_end"]),
                defaults={
                    "event_type": EventType.objects.get(type_name="Lecture")
                })
        return redirect(reverse("gamification:changelist", kwargs={"model_name": "event"}))

@permission_required("gamification.import_task", raise_exception=True)
@login_required
def import_task(request):
    if request.method == "GET":
        tasks = mittuib.import_tasks()
        items = [
            {
                "task_name": task["task_name"],
                "task_mittuib_id": task["task_mittuib_id"],
                "task_deadline": task["task_deadline"],
            } for task in tasks
        ]

        context = {
            "title": "Import tasks from MittUiB",
            "items": items,
            "opts": TaskAdmin(Task, gamification_site).opts,
            "has_view_permission": TaskAdmin(Task, gamification_site).has_view_permission(request),
        }
        context.update(gamification_site.each_context(request))
        return render(request, "gamification/import/import_tasks.html", context)
    if request.method == "POST":
        form_data = request.POST.getlist('_selected_action')
        for data_str in form_data:
            json_str = data_str.replace("'", '"')
            data = json.loads(json_str)
            if data["task_deadline"] == "None":
                data["task_deadline"] = None
            Task.objects.update_or_create( 
                task_mittuib_id=data["task_mittuib_id"],
                defaults={
                    "task_name": data["task_name"],
                    "task_deadline": data["task_deadline"]
                    }
                )

    return redirect(reverse("gamification:changelist", kwargs={"model_name": "task"}))

@permission_required("gamification.import_studentid", raise_exception=True)
@login_required
def import_studentid(request):
    if request.method == 'GET':
        studentids = mittuib.import_users(["student"])
        items = [
            {
                "sid": studentid["sid"], 
                "mittuib_id": studentid["mittuib_id"]
            } for studentid in studentids]
        is_popup = '_popup' in request.GET
        title = "Import student IDs from MittUiB"
        context = {
            "is_popup": is_popup,
            "title": title,
            "items": items,
            "opts": StudentIDAdmin(StudentID, gamification_site).opts,
            "has_view_permission": StudentIDAdmin(StudentID, gamification_site).has_view_permission(request),
            }
        context.update(gamification_site.each_context(request))
        return render(request, "gamification/import/import_studentids.html", context)
    if request.method == 'POST':
        form_data = request.POST.getlist('_selected_action')
        for data_str in form_data:
            json_str = data_str.replace("'", '"')
            data = json.loads(json_str)
            StudentID.objects.get_or_create(
                sid=data["sid"], 
                mittuib_id=data["mittuib_id"]
            )

    return redirect("gamification:changelist", "studentid")

@permission_required("gamification.import_staffid", raise_exception=True)
@login_required
def import_staffid(request):
    if request.method == 'GET':
        roles = [r.role.lower() for r in StaffRole.objects.all()]
        staffids = mittuib.import_users(roles)
        items = [
            {
                "name": staffid["name"],
                "sid": staffid["sid"], 
                "mittuib_id": staffid["mittuib_id"],
                "role": staffid["role"]
            } for staffid in staffids]
        is_popup = '_popup' in request.GET
        title = "Import staff IDs from MittUiB"
        context = {
            "is_popup": is_popup,
            "title": title,
            "items": items,
            "opts": StaffIDAdmin(StaffID, gamification_site).opts,
            "has_view_permission": StaffIDAdmin(StaffID, gamification_site).has_view_permission(request),
            }
        context.update(gamification_site.each_context(request))
        return render(request, "gamification/import/import_staffids.html", context)
    if request.method == 'POST':
        form_data = request.POST.getlist('_selected_action')
        for data_str in form_data:
            json_str = data_str.replace("'", '"')
            data = json.loads(json_str)
            StaffID.objects.update_or_create(
                sid=data["sid"],
                defaults={
                    "role": StaffRole.objects.get(role=data["role"])
                }
            )

    return redirect("gamification:changelist", "staffid")

def register_donetask(request):
    students = [s.student_id.mittuib_id for s in Student.objects.all()]
    tasks = [t.task_mittuib_id for t in Task.objects.all()]
    mittuib.register_donetask(students, tasks)
    return redirect("gamification:changelist", "donetask")

def register_hasbadge(request):
    badges = Badge.objects.all()

    for badge in badges:
        students = run_select_students(command=badge.badge_req_code)

        for student in students:
            student = Student.objects.get(id=student[0])
            experiment_group = student.user.groups.filter(name__contains="Experiment").first()
            if (badge.high_control and not experiment_group.name == "Experiment_High"):
                continue
            if (not badge.high_control and not experiment_group.name == "Experiment_Low"):
                continue
            HasBadge.objects.get_or_create(student=student, badge=badge, defaults={"timestamp": timezone.now()})

    return redirect("gamification:changelist", "hasbadge")

class SignatureNotActivated(BadData):
    """Exception raised when signature has not been activated yet, as specified by actication_time."""
    def __init__(self, message="Signature is not active yet."):
        self.message = message
        super().__init__(self.message)

# Generated by Microsoft CoPilot
@login_required
def register_attendance(request, token):
    serializer = URLSafeTimedSerializer(settings.SECRET_KEY)
    try:
        data = serializer.loads(token)
        activation_datetime = parse_datetime(data["activation_datetime"])
        if timezone.now() > activation_datetime + timedelta(minutes=25):
            raise SignatureExpired("The registration code has expired.")
        if timezone.now() < activation_datetime:
            raise SignatureNotActivated()
    except SignatureExpired:
        messages.error(request, "The registration code has expired.")
    except SignatureNotActivated:
        activation_time_str = timezone.localtime(activation_datetime).strftime("%d.%m.%Y, %H:%M")
        messages.error(request, "The registration code is not active yet. Try again at " + activation_time_str)
    except BadSignature:
        messages.error(request, "The registration code does not exist.")
    else:
        with transaction.atomic():
            user = request.user
            if (user.groups.filter(name="Student").exists()):
                student = Student.objects.get(user=user)
                event = Event.objects.get(pk=data["pk"])

                _, created = HasAttended.objects.get_or_create(
                    student = student,
                    event = event,
                    defaults={
                        "timestamp": timezone.now()
                    }
                )

                if created:
                    experiment_group = user.groups.filter(name__contains="Experiment").first()
                    if (experiment_group.name == "Experiment_Control"):
                        messages.success(request, f"Successfully registered attendance for {event}!")
                    else:
                        messages.success(request, f"Successfully registered attendance for {event}. You gained {event.event_type.type_points} points!")
 
                else:
                    messages.warning(request, f"You have already registered attendance for {event}.")
            else:
                messages.warning(request, "You are not a student and cannot register attendance for events.")
    return redirect("index")

import qrcode
from qrcode.image.svg import SvgPathImage
from gamification.forms import QrCodeActivationForm
@login_required
@permission_required("gamification.create_qr_code_for_event", raise_exception=True)
def generate_qrcode(request, pk):
    context = {
        "title": f"QR Code for event",
        "subtitle": f"{Event.objects.get(pk=pk)}",
        "opts": EventAdmin(Event, gamification_site).opts,
        "has_view_permission": EventAdmin(Event, gamification_site).has_view_permission(request),
    }
    context.update(gamification_site.each_context(request))
    
    if request.method == "GET":
        hidden_form = QrCodeActivationForm()
        form = QrCodeActivationForm({"activation_date": timezone.now().date(), "activation_time": timezone.localtime(timezone.now()).time()})

        context.update({
            "hidden_form": hidden_form,
            "form": form,
            "event_pk": pk,
        })

    elif request.method == "POST":
        hidden_form = QrCodeActivationForm({"activation_date": timezone.now().date(), "activation_time": timezone.localtime(timezone.now()).time()})
        form = QrCodeActivationForm(request.POST)
        
        activation_date = None
        activation_time = None
        
        if form.is_valid():
            activation_date = form.cleaned_data["activation_date"]
            activation_time = form.cleaned_data["activation_time"]

        elif hidden_form.is_valid():
            activation_date = hidden_form.cleaned_data["activation_date"]
            activation_time = hidden_form.cleaned_data["activation_time"]

        local_tz = timezone.get_current_timezone()
        activation_datetime = timezone.make_aware(datetime.combine(activation_date, activation_time), local_tz)
        activation_datetime_display = timezone.localtime(activation_datetime).strftime("%d.%m.%Y, %H:%M")

        relative_url = generate_timed_relative_url("gamification:register_attendance", pk, str(activation_datetime))
        absolute_url = request.build_absolute_uri(relative_url)
        
        img = qrcode.make(absolute_url, image_factory=SvgPathImage)
        file_name = f"admin/img/qr-codes/event_{pk}.svg"
        img.save(f"{settings.BASE_DIR}/static/{file_name}")
        messages.info(request, "Generated timed url: " + absolute_url + ", activating at " + activation_datetime_display)
            
        context.update({
            "hidden_form": hidden_form,
            "form": form if form.is_valid() else hidden_form,
            "event_pk": pk,
            "qrcode": file_name,
            "url": absolute_url,
        })

    context.update(gamification_site.each_context(request))
    return render(request, "event/qr-code.html", context=context)

from badgeadmin.settings import DISCORD_ANNOUNCEMENT_CHANNEL_ID
@login_required
def share_leaderboard(request):
    if (request.user.groups.filter(name="Teacher").exists()):
        message = discord.generate_leaderboard_message(5)
        channel_id = DISCORD_ANNOUNCEMENT_CHANNEL_ID
        data = {
            "content": message
        }
        discord.message_channel(channel_id, data)
        return redirect("index")
    else:
        raise PermissionDenied()

def alert_students(request):
    discord.alert_students()
    return redirect("gamification:app_index")

@staff_member_required
@permission_required("gamification.view_student")
def summarize_points(request):
    query = request.GET.get("q")
    if not query:
        query = ""

    point_information = [{
        "student": student,
        "experiment_group": student.user.groups.filter(name__contains="Experiment").first(),
        "badge_points": (
            0 if student.user.groups.filter(name__contains="Experiment_Control")
            else HasBadge.objects.filter(student=student).aggregate(total=Sum("badge__badge_points"))["total"] or 0
        ),
        "event_points": (
            0 if student.user.groups.filter(name__contains="Experiment_Control")
            else HasAttended.objects.filter(student=student).aggregate(total=Sum("event__event_type__type_points"))["total"] or 0

        ),
        "message_points": (
            0 if student.user.groups.filter(name__contains="Experiment_Control")
            else DiscordMessage.objects.filter(student=student).aggregate(total=Sum(Case(When(gave_point=True, then=Value(1))), default=Value(0), output_field=IntegerField()))["total"]
        ),
    } for student in Student.objects.all().filter(Q(user__username__icontains=query))]

    for item in point_information:
        expected_points = item.get("badge_points") + item.get("event_points") + item.get("message_points")
        if expected_points != item.get("student").student_total_points:
            messages.error(request, "Not all students' points match the expected value. Consider recalculating points.")
            break
    else:
        messages.info(request, "All students' points match the expected values!")


    context = {
        "title": "Summarize points",
        "point_information": point_information,
        "query": query,
        "has_view_permission": request.user.has_perm("gamification.view_student"),
        "opts": StudentAdmin(Student, gamification_site).opts
    }
    context.update(gamification_site.each_context(request))
    return render(request, "gamification/summarize_points.html", context)

@staff_member_required
def summarize_student(request, pk):
    student = Student.objects.get(pk=pk)
    context = {
        "title": "Summarize points",
        "has_view_permission": request.user.has_perm("gamification.view_student"),
        "experiment_group": student.user.groups.filter(name__contains="Experiment").first(),
        "opts": StudentAdmin(Student, gamification_site).opts,
        "student": student,
        "has_badges": HasBadge.objects.filter(student=student),
        "attended_events": HasAttended.objects.filter(student=student),
        "discord_messages": DiscordMessage.objects.filter(student=student),
    }
    context.update(gamification_site.each_context(request))
    return render(request, "gamification/summarize_student.html", context)

@staff_member_required
def recalculate_points(request):
    for student in Student.objects.all():
        print("Student:", student)
        student.subtract_points(student.student_total_points)
        experiment_group = student.user.groups.filter(name__contains="Experiment").first()

        for hasbadge in HasBadge.objects.filter(student=student):
            student.add_points(hasbadge.badge.badge_points)
            print(f"Added {hasbadge.badge.badge_points} points for badge {hasbadge.badge}")
        
        if not experiment_group.name == "Experiment_Control":
            for hasattended in HasAttended.objects.filter(student=student):
                student.add_points(hasattended.event.event_type.type_points)
                print(f"Added {hasattended.event.event_type.type_points} points for badge {hasattended.event}")

        
        discord_messages = DiscordMessage.objects.filter(student=student)
        if experiment_group.name == "Experiment_Control":
            discord_messages.update(gave_point=False)
            print("Setting all discord messages to not give point.")

        for message in discord_messages:
            if message.gave_point:
                student.add_points(1)
                print("Adding one point for discord message")
    messages.info(request, "Recalculated points.")

    return redirect("gamification:summarize_points")