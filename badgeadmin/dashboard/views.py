from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.db import transaction
from django.db.models.expressions import F
from django.utils import timezone
from datetime import timedelta

from allauth.socialaccount.models import SocialAccount

from sites import gamification_site
from account.forms import DiscordUsernameForm, DiscordAndFeideUsernameForm
from discord import verify_discord_user
from gamification.models import StudentID, Student, HasBadge, Task, Event, HasAttended
from monitoring.models import DiscordMessage, PageAccess
from .models import Feedback

# Create your views here.

def get_leaderboard():
    return Student.objects.filter(user__groups__name__in=["Experiment_High", "Experiment_Low"]).distinct().order_by("-student_total_points")


@login_required
def index(request):
    user = request.user

    #---------- NON-REGISTERED STUDENT ---------------
    if (user.groups.filter(name="NoDiscord").exists()):
        return redirect("verification")
    
    context = {
        "app_list": gamification_site.get_app_list(request),
        "title": "Home",
    }
    context.update(gamification_site.each_context(request))
    
    #---------- STUDENT DASHBOARD ---------------
    if (user.groups.filter(name="Student").exists()):
        context.update({
            "first_name": user.first_name
        })

        experiment_group = user.groups.filter(name__contains="Experiment").first()

        if (experiment_group.name != "Experiment_Control"):
            # BOTH EXPERIMENT GROUPS
            student = Student.objects.get(user=user)
            has_badges = HasBadge.objects.filter(student=student).order_by("-timestamp")
            upcoming_tasks = Task.objects.filter(task_deadline__gte=timezone.now()).order_by(F("task_deadline").asc(nulls_last=True))
            upcoming_events = Event.objects.filter(event_end__gte=timezone.now()).order_by("event_start")
            attended_events = HasAttended.objects.all().filter(student=student)
            messages_sent = DiscordMessage.objects.filter(student=student, gave_point=True)

            context.update({
                "latest_badges": has_badges[:5],
                "upcoming_tasks": upcoming_tasks[:5],
                "upcoming_events": upcoming_events[:5],
                "total_points": student.student_total_points,
                "total_badges": has_badges.count(),
                "total_events": attended_events.count(),
                "total_messages": messages_sent.count()
            })

            # HIGH CONTROL EXPERIMENT GROUP
            if (experiment_group.name == "Experiment_High"):
                leaderboard = get_leaderboard()
                index = list(leaderboard).index(student)

                rank = index + 1
                points_to_next_rank = leaderboard[index - 1].student_total_points - student.student_total_points if rank != 1 else 0

                context.update({
                    "rank": rank,
                    "points_to_next_rank": points_to_next_rank,
                })
        else:
            return render(request, "dashboard/control_dashboard.html", context)

        return render(request, "dashboard/student_dashboard.html", context)
    
    #---------- TEACHER DASHBOARD ---------------
    if (user.groups.filter(name="Teacher").exists() or user.groups.filter(name="Ta").exists()):
        today = timezone.now()
        start_of_week = today - timedelta(days=today.weekday())
        start_of_week = start_of_week.replace(hour=0, minute=0, second=0, microsecond=0)
        badges = HasBadge.objects.filter(timestamp__gte=start_of_week)
        events = HasAttended.objects.filter(student__user__groups__name__in=["Experiment_High", "Experiment_Low"]).filter(timestamp__gte=start_of_week)
        upcoming_events = Event.objects.filter(event_end__gte=timezone.now()).order_by("event_start")
        messages = DiscordMessage.objects.filter(gave_point=True).filter(timestamp__gte=start_of_week)

        teacher = user.groups.filter(name="Teacher").exists()
        has_create_qr_code_for_event_permission = user.has_perm("gamification.create_qr_code_for_event")
        view_student_permission = user.has_perm("view_student")

        total_points = 0
        for badge in badges:
            total_points += badge.badge.badge_points
        for event in events:
            total_points += event.event.event_type.type_points
        for _ in messages:
            total_points += 1

        context.update({
             "total_badges": badges.count(),
             "total_events": events.count(),
             "total_messages": messages.count(),
             "total_points": total_points,
             "teacher": teacher,
             "upcoming_events": upcoming_events[:5],
             "has_create_qr_code_for_event_permission": has_create_qr_code_for_event_permission,
             "view_student_permission": view_student_permission,

        })
        return render(request, "dashboard/teacher_dashboard.html", context)

    return render(request, "gamification/index.html", context)

@permission_required('gamification.view_badge', raise_exception=True)
def leaderboard(request):
    # Register page access
    user = request.user
    student = Student.objects.filter(user=user)
    if (student.exists()):
        PageAccess.objects.create(student=student.first(), page="Leaderboard", timestamp=timezone.now())
    
    teacher = request.user.groups.filter(name="Teacher").exists()
    view_student_permission = request.user.has_perm("gamification.view_student")
    leaderboard = get_leaderboard()

    context = {
        "title": "Leaderboard",
        "app_list": gamification_site.get_app_list(request),
        "leaderboard": leaderboard[:5],
        "teacher": teacher,
        "view_student_permission": view_student_permission,
    }
    context.update(gamification_site.each_context(request))
    return render(request, "dashboard/leaderboard_view.html", context)

def validate_feide_access(request, feide_id):
    """
    Checks if the given feide ID is on the list of StudentIDs.
    If not, an error message is scheduled.
    
    Returns True if the feide ID has access to the page, and
    False if not.
    """
    if not StudentID.objects.filter(sid=feide_id).exists():
            messages.error(request, 
                            """
                            Your feide username does not have access to this page. 
                            Make sure you typed it correctly or contact the page 
                            administration if you think this is wrong.
                            """
                            )
            return False
    return True

def get_student_id_from_form(request, form):
    """
    Gets the StudentID from a form containing a feide ID.
    If the feide ID does not have access to the page, an
    error message is scheduled.

    Returns a StudentID object if such an object exists
    and None if not.
    """
    feide_username = form.cleaned_data["feide_username"]
    if validate_feide_access(request, feide_username):
        feide_id = feide_username
        return StudentID.objects.get(sid=feide_id)
    else:
        return None

def get_student_id_from_feide_social_account(request):
    """
    Gets the StudentID object for the feide social account 
    sending the request. If the social account is not a feide 
    login, the function will throw and exception.

    Return a StudentID object if such an object exists
    and throw exception if not.
    """
    user = request.user
    social_account = SocialAccount.objects.get(user=user)
    extra_data = social_account.extra_data
    feide_id = extra_data["https://n.feide.no/claims/eduPersonPrincipalName"].split("@")[0]
    return StudentID.objects.get(sid=feide_id)

def is_unique_ids(request, discord_id, student_id):
    """
    Checks if there exists a Student object with the given 
    discord id or Student id and schedules an error message if so.
    Returns true if both usernames are unique, and false if not.
    """
    # Check unique discord username
    unique_usernames = True
    if Student.objects.filter(student_discord_id=discord_id):
        unique_usernames = False
        messages.error(request, 
                        """
                        Someone has already created a user with this discord username.
                        Please contact the page administration if you think this is wrong.
                        """)

    # Check unique feide username
    if Student.objects.filter(student_id=student_id):
        unique_usernames = False
        messages.error(request, 
                        """
                        Someone has already created a user with this feide username.
                        Please contact the page administration if you think this is wrong.
                        """)
    return unique_usernames

def validate_discord_username(request, form, discord_username):
    """
    Creates a Student object connected to the given user
    if the given discord username is valid.

    If the user is not logged in with feide, a form containing
    the feide username must be provided.
    
    If the discord username is invalid, an error message is scheduled.

    """
    user = request.user
    discord_id = verify_discord_user(discord_username)
    if (discord_id):
            with transaction.atomic():
                if "feide_username" in request.POST:
                    student_id = get_student_id_from_form(request, form)
                else:
                    student_id = get_student_id_from_feide_social_account(request)

                if student_id and is_unique_ids(request, discord_id, student_id):
                    Student.objects.create(user=user, student_id=student_id, student_discord_id=discord_id)
    else:
        messages.error(request, 
                        """
                        We could not find your discord user. 
                        Please make sure you wrote the correct name,
                        and make sure that you have joined the discord server.
                        If your username was correct, our Discord access is overloaded. Please retry in two minutes.
                        """)


@login_required
def verify_user(request):
    user = request.user
    if not user.groups.filter(name="NoDiscord").exists():
        return redirect("index")
    if request.method == "GET":
            # Ask for feide is in form if not provided through social login
            is_feide = SocialAccount.objects.filter(user=user, provider="openid_connect").exists()
            if (is_feide):
                form = DiscordUsernameForm()
            else:
                form = DiscordAndFeideUsernameForm()
            context = {
                "title": "Finish registration",
                "message": """
                            You have not finished registration! 
                            Please submit your discord username to start receiving badges and points.
                            """,
                "form": form,
            }

            context.update(gamification_site.each_context(request))
            return render(request, "gamification/claim_discord_user.html", context)
    
    elif request.method == "POST":
        # Determine type of form
        if "feide_username" in request.POST:
            form = DiscordAndFeideUsernameForm(request.POST)
        else:
            form = DiscordUsernameForm(request.POST)
        
        if form.is_valid():
            discord_username = form.cleaned_data["discord_username"]
            try:
                validate_discord_username(request, form, discord_username)
            except Exception as e:
                print("Error: ", e)
                messages.error(request,
                            """
                            There was an error when trying to verify your username.
                            Please wait a minute and try again.
                            If the error persists, please contact the site administration.
                            """)
    return redirect("index")
    
@login_required
def submit_feedback(request):
    if request.method == "POST":
        form_data = request.POST.get('feedback')
        with transaction.atomic():
            try:
                Feedback.objects.create(message=form_data)
                messages.success(request, "Thank you for your valuable feedback!")
            except:
                messages.error(request, "Something went wrong when submitting your feedback. Please try again.")
            

    return redirect("index")

def user_agreement(request):
    context = {
        "title": "User Agreement"
    }
    return render(request, "dashboard/user_agreement.html", context)

def access_denied(request):
    context = {
        "title": "Access Denied"
    }
    return render(request, "gamification/access_denied.html", context)