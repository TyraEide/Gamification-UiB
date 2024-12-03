from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from sites import gamification_site
import mittuib
from .account.forms import DiscordUsernameForm
from .models import Student, StudentID
from allauth.socialaccount.models import SocialAccount
from discord import verify_discord_user
from django.contrib.auth.models import Group


# Create your views here.
@login_required
def index(request):
    if request.method == "POST":
        user = request.user
        form = DiscordUsernameForm(request.POST)
        if form.is_valid():
            discord_username = form.cleaned_data["discord_username"]
            try :
                discord_id = verify_discord_user(discord_username)
                if (discord_id):
                    print(discord_id)
                    social_account = SocialAccount.objects.get(user=user)
                    extra_data = social_account.extra_data
                    feide_id = extra_data["https://n.feide.no/claims/eduPersonPrincipalName"].split("@")[0]
                    student_id = StudentID.objects.get(sid=feide_id)
                    
                    no_discord_group = Group.objects.get(name="NoDiscord")
                    student_group = Group.objects.get(name="Student")
                    
                    Student.objects.create(student_id=student_id, student_discord_id=discord_id)
                    user.groups.remove(no_discord_group)
                    user.groups.add(student_group)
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
        return redirect(reverse("index"))
    
    elif request.method == "GET":
        user = request.user
        if (user.groups.filter(name="NoDiscord").exists()):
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
            
        context = {
            "title": "Home",
            "app_list": gamification_site.get_app_list(request)
        }
        context.update(gamification_site.each_context(request))
        
        return render(request, "gamification/index.html", context)

@login_required
def register_donetask(request):
    mittuib.register_donetask()
    return redirect(reverse('index'))

def access_denied(request):
    context = {
        "title": "Access Denied"
    }
    return render(request, "gamification/access_denied.html", context)