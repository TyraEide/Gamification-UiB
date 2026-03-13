from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.admin.views.decorators import staff_member_required
from django.apps import apps
from django.conf import settings
from django.db import transaction
from django.db.models import Sum, Case, When, Value, IntegerField, Q, Count
from django.core.exceptions import PermissionDenied
from datetime import datetime, timedelta
from gamification.apps import GamificationConfig
import mittuib
import discord
from sites import gamification_site
from .models import Event, EventType, StudentID, Task, Badge, Student, HasBadge, StaffRole, StaffID, HasAttended, DoneTask, Setting
from .admin import EventAdmin, TaskAdmin, StudentIDAdmin, StaffIDAdmin, StudentAdmin
from monitoring.models import DiscordMessage
import json
from django.utils.dateparse import parse_datetime
from util import run_select_students, generate_timed_relative_url
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature, BadData
from django.utils import timezone
import json
from django.http import JsonResponse


app_name = GamificationConfig.name

# Create your views here.
@login_required
def app_index(request):
    return gamification_site.app_index(request, app_name)

@login_required
def changelist(request, model_name: str):
    model = apps.get_model(app_name, model_name)
    admin_class = gamification_site._registry.get(model)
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
def get_model_objects(request, model_name):
    try: 
        model = apps.get_model(model_name)
    except LookupError:
        return JsonResponse({"error": f"Model {model_name} not found."}, status=404)
    
    if not request.user.has_perm(f"{model._meta.app_label}.view_{model._meta.model_name}"):
        return JsonResponse({"error": "Forbidden"}, status=403)

    objects = model.objects.all()
    results = [{"id": obj.pk, "display_name": str(obj)} for obj in objects]
    return JsonResponse({"results": results})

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
    students = [s.student_id.mittuib_id for s in Student.objects.filter(is_active=True)]
    tasks = [t.task_mittuib_id for t in Task.objects.all()]
    mittuib.register_donetask(students, tasks)
    return redirect("gamification:changelist", "donetask")


def get_students_who_meet_badge_requirement(requirements):
    """
    Takes the json requirement field from a badge as argument and returns all students who meet the badge's requirement.
    """
    result = []
    # TODO: iterate through json_string in case there are more than one requirement
    for requirement in requirements:
        print("Getting model")
        objs = apps.get_model(requirement["model"]).objects
        objs_students = objs.values(requirement["student_field"])

        objs_treated = objs_students
        print("Summing")
        for s in requirement["sum"]:
            objs_treated = objs_treated.annotate(**{s["name"]: Sum(s["field"])})
        
        print("counting")
        for c in requirement["count"]:
            objs_treated = objs_treated.annotate(**{c["name"]: Count(c["field"])})

        print("ordering")
        for o in requirement["order_by"]:
            objs_treated.order_by(f"{o}")
        # TODO: Bring back iteration through filters. Implement a button to add more filters under the same category in the creation widget.
        print("filtering")
        f = requirement["filter"]
        variable = f["field"]
        condition = f["condition"]
        values = condition["values"]
        
        if condition["type"] == "object":
            model = apps.get_model(condition["keyword"])

            id = int(values[0])
            obj = model.objects.filter(pk=id).first()
            objs_treated = objs_treated.filter(**{variable: obj})
        else:
            if condition["type"] == "number":
                for index in range(len(values)):
                    values[index] = (int(values[index]))
            if len(values) < 2:
                values = values[0]
            else:
                values = tuple(condition["values"])
            

            objs_treated = objs_treated.filter(**{f"{variable}__{condition["keyword"]}": values})

        #  TODO: Implement a limitation field in the badge requirement editor
        # if requirement["limit"]:
        #     objs_treated = objs_treated[:requirement["limit"]]
        result.extend(objs_treated.values_list("student_id"))

    return result


def register_hasbadge(request):
    badges = Badge.objects.all()

    for badge in badges:
        try:
            students = get_students_who_meet_badge_requirement(badge.badge_requirement)
            for student in students:
                student = Student.objects.get(id=student[0])
                HasBadge.objects.get_or_create(student=student, badge=badge, defaults={"timestamp": timezone.now()})
        except KeyError as e:
            print(f"[KeyError] The badge {badge.badge_name} (pk={badge.pk}) is missing a field in the requirement code: {e}")
            continue
        except Exception as e:
            print(f"The badge {badge.badge_name} (pk={badge.pk}) produced the following error: {e}")

        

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
                    messages.success(request, f"Successfully registered attendance for {event}.{f' You gained {event.event_type.type_points} points!' if Setting.objects.get(name='points').on else ''}")
 
                else:
                    messages.warning(request, f"You have already registered attendance for {event}.")
            else:
                messages.warning(request, "You are not a student and cannot register attendance for events.")
    return redirect("index")

import qrcode
from qrcode.image.styledpil import StyledPilImage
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
        
        img = qrcode.make(absolute_url, image_factory=StyledPilImage)
        file_name = f"admin/img/qr-codes/event_{pk}.png"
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

@permission_required("gamification.view_student", raise_exception=True)
def summarize_points(request):
    query = request.GET.get("q")
    if not query:
        query = ""

    discord_on = Setting.objects.get(name="discord").on
    badges_on = Setting.objects.get(name="badges").on
    tasks_on = Setting.objects.get(name="tasks").on
    events_on = Setting.objects.get(name="events").on
    points_on = Setting.objects.get(name="points").on

    point_information = [{
        "student": student,
        "badge_points": HasBadge.objects.filter(student=student).aggregate(total=Sum("badge__badge_points"))["total"] or 0,
        "event_points": HasAttended.objects.filter(student=student).aggregate(total=Sum("event__event_type__type_points"))["total"] or 0,
        "message_points": DiscordMessage.objects.filter(student=student).aggregate(total=Sum(Case(When(gave_point=True, then=Value(1))), default=Value(0), output_field=IntegerField()))["total"],
    } for student in Student.objects.all().filter(Q(user__username__icontains=query))]

    for item in point_information:
        expected_points = item.get("badge_points") + item.get("event_points") + item.get("message_points")
        if expected_points != item.get("student").student_total_points:
            messages.error(request, "Not all students' points match the expected value. Consider recalculating points.")
            break
    else:
        messages.info(request, "All students' points match the expected values!")


    context = {
        "title": "Summarize student activity",
        "point_information": point_information,
        "discord_on": discord_on,
        "badges_on": badges_on,
        "tasks_on": tasks_on,
        "events_on": events_on,
        "points_on": points_on,
        "query": query,
        "has_view_permission": request.user.has_perm("gamification.view_student"),
        "has_change_permission": request.user.has_perm("gamification.change_student"),
        "opts": StudentAdmin(Student, gamification_site).opts
    }
    context.update(gamification_site.each_context(request))
    return render(request, "gamification/summarize_points.html", context)

@permission_required("gamification.view_student", raise_exception=True)
def summarize_student(request, pk):
    student = Student.objects.get(pk=pk)
    discord_on = Setting.objects.get(name="discord").on
    badges_on = Setting.objects.get(name="badges").on
    tasks_on = Setting.objects.get(name="tasks").on
    events_on = Setting.objects.get(name="events").on
    points_on = Setting.objects.get(name="points").on

    context = {
        "title": "Summarize activity",
        "has_view_permission": request.user.has_perm("gamification.view_student"),
        "opts": StudentAdmin(Student, gamification_site).opts,
        "student": student,
        "has_badges": HasBadge.objects.filter(student=student),
        "attended_events": HasAttended.objects.filter(student=student),
        "discord_on": discord_on,
        "badges_on": badges_on,
        "tasks_on": tasks_on,
        "events_on": events_on,
        "points_on": points_on,
    }

    if (discord_on):
        context.update({
            "discord_messages": DiscordMessage.objects.filter(student=student)
        })


    context.update(gamification_site.each_context(request))
    return render(request, "gamification/summarize_student.html", context)

@permission_required("gamification.change_student", raise_exception=True)
def recalculate_points(request):
    for student in Student.objects.all():
        student.subtract_points(student.student_total_points)

        for hasbadge in HasBadge.objects.filter(student=student):
            student.add_points(hasbadge.badge.badge_points)
        
        for hasattended in HasAttended.objects.filter(student=student):
            student.add_points(hasattended.event.event_type.type_points)
            print(f"Added {hasattended.event.event_type.type_points} points for badge {hasattended.event}")

        discord_messages = DiscordMessage.objects.filter(student=student)
        
        for message in discord_messages:
            if message.gave_point:
                student.add_points(1)

    messages.info(request, "Recalculated points.")

    return redirect("gamification:summarize_points")