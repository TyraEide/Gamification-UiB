from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models.expressions import F
from django.utils import timezone

from allauth.socialaccount.models import SocialAccount

from sites import gamification_site
from account.forms import DiscordUsernameForm, DiscordAndFeideUsernameForm
from discord import verify_discord_user
from gamification.models import StudentID, Student, HasBadge, Task, Event
from .models import Feedback

# Create your views here.
@login_required
def index(request):
    user = request.user

    #---------- NON-REGISTERED STUDENT ---------------
    if (user.groups.filter(name="NoDiscord").exists()):
        return redirect("verification")
        
    context = {
        "title": "Home",
        "app_list": gamification_site.get_app_list(request)
    }
    context.update(gamification_site.each_context(request))
    
    #---------- STUDENT DASHBOARD ---------------
    if (user.groups.filter(name="Student").exists()):
        student = Student.objects.get(user=user)
        has_badges = HasBadge.objects.filter(student=student).order_by("-timestamp")
        upcoming_tasks = Task.objects.all().filter(task_deadline__gte=timezone.now()).order_by(F("task_deadline").asc(nulls_last=True))
        upcoming_events = Event.objects.all().filter(event_start__gte=timezone.now()).order_by("event_start")

        context.update({
             "latest_badges": has_badges[:5],
             "upcoming_tasks": upcoming_tasks[:5],
             "upcoming_events": upcoming_events[:5],
             "first_name": user.first_name,
             "total_points": student.student_total_points,
             "total_badges": has_badges.count()
        })
        return render(request, "dashboard/student_dashboard.html", context)
    
    #---------- TEACHER DASHBOARD ---------------
    if (user.groups.filter(name="Teacher").exists()):
        leaderboard = Student.objects.all().order_by("-student_total_points")

        start_of_week_day = timezone.now().day - timezone.now().weekday()
        start_of_week = timezone.now().replace(day=start_of_week_day, hour=0, minute=0, second=0, microsecond=0)
        badges = HasBadge.objects.filter(timestamp__gte=start_of_week)
        number_of_badges = badges.__len__()
        total_points = 0
        for badge in badges:
            total_points += badge.badge.badge_points

        context.update({
             "leaderboard": leaderboard[:5],
             "number_of_badges": number_of_badges,
             "total_points": total_points,
        })
        return render(request, "dashboard/teacher_dashboard.html", context)

    return render(request, "gamification/index.html", context)
    
@login_required
def verify_user(request):
    user = request.user
    if not user.groups.filter(name="NoDiscord").exists():
        return redirect("index")
    if request.method == "GET":
            is_feide = SocialAccount.objects.filter(user=user, provider="openid_connect").exists()
            if (is_feide):
                form = DiscordUsernameForm()
            else:
                form = DiscordAndFeideUsernameForm()
            context = {
                "title": "Finish registration",
                "message": """
                            You have not finished registration! 
                            Please submit your discord username to start receiving badges and points.""",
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
            # Try verifying Discord user
            discord_username = form.cleaned_data["discord_username"]
            try :
                discord_id = verify_discord_user(discord_username)
                if (discord_id):
                        with transaction.atomic():
                            user = request.user
                            # Extract feide_id from form if not social login with feide
                            if "feide_username" in request.POST:
                                feide_id = form.cleaned_data["feide_username"]
                                if not StudentID.objects.filter(sid=feide_id).exists():
                                    messages.error(request, 
                                                   """
                                                   Your feide username does not have access to this page. 
                                                   Make sure you typed it correctly or contact the page 
                                                   administration if you think this is wrong.
                                                   """)
                                    return redirect("index")
                            # Extract feide_id from login if social login with feide
                            else:
                                social_account = SocialAccount.objects.get(user=user)
                                extra_data = social_account.extra_data
                                feide_id = extra_data["https://n.feide.no/claims/eduPersonPrincipalName"].split("@")[0]
                            student_id = StudentID.objects.get(sid=feide_id)
                            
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
                            if not unique_usernames:
                                return redirect("index")

                            Student.objects.create(user=user, student_id=student_id, student_discord_id=discord_id)
                else:
                    messages.error(request, 
                                   """
                                   We could not find your user. 
                                   Please make sure you wrote the correct name,
                                   and make sure that you have joined the discord server.
                                   If Discord is down, you may have to wait for a bit before trying again.""")
                    return redirect("index")
            except Exception as e:
                print("Error: ", e)
                messages.error(request,
                            """
                            There was an error when trying to verify your username.
                            Please wait a minute and try again.
                            If the error persists, please contact the site administration.
                            """)
                return redirect("index")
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
