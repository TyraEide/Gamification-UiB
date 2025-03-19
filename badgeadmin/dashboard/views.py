from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models.expressions import F
from django.utils import timezone

from allauth.socialaccount.models import SocialAccount

from sites import gamification_site
from account.forms import DiscordUsernameForm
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
            form = DiscordUsernameForm()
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
        form = DiscordUsernameForm(request.POST)
        if form.is_valid():
            discord_username = form.cleaned_data["discord_username"]
            try :
                discord_id = verify_discord_user(discord_username)
                if (discord_id):
                        with transaction.atomic():
                            user = request.user
                            social_account = SocialAccount.objects.get(user=user)
                            extra_data = social_account.extra_data
                            feide_id = extra_data["https://n.feide.no/claims/eduPersonPrincipalName"].split("@")[0]
                            student_id = StudentID.objects.get(sid=feide_id)
                            Student.objects.create(user=user, student_id=student_id, student_discord_id=discord_id)
                else:
                    form = DiscordUsernameForm()
                    context = {
                        "title": "Could not find user",
                        "message": """
                                    We could not find your user. 
                                    Please make sure you wrote the correct name,
                                    and make sure that you have joined the discord server.
                                    If Discord is down, you may have to wait for a bit before trying again.
                                    """,
                        "form": form
                    }
                    return render(request, "gamification/claim_discord_user.html", context)
            except Exception as e:
                print("Error: ", e)
                context = {
                "title": "Error occured",
                "message": """
                            There was an error when trying to verify your username.
                            Please wait a minute and try again.
                            If the error persists, please contact the site administration.
                            """,
                "form": form,
                }
                return render(request, "gamification/claim_discord_user.html", context)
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
