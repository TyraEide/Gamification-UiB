import os
import requests
from gamification.models import Student, Badge, HasBadge
from questionnaire.models import Survey
from django.db import transaction
from badgeadmin.settings import DISCORD_TOKEN, DISCORD_GUILD_ID
import time

def verify_discord_user(username):
    bot_token = DISCORD_TOKEN
    guild_id = DISCORD_GUILD_ID
    url = f"https://discord.com/api/v10/guilds/{guild_id}/members/search"

    try:
        response = requests.get(url, headers={"Authorization": f"Bot {bot_token}"}, params={"query": username})

        if response.status_code == 200:
            members = response.json()
            for member in members:
                if member["user"]["username"] == username:
                    return member["user"]["id"]
            return ""
        elif response.status_code == 429:
            print("Discord api overloaded.")
            return ""
        else:
            print("Error:", response.status_code)
            return ""
        
    except requests.exceptions.RequestException as e:
        print("Error: ", e)
        return ""
    
def generate_leaderboard_message(places: int):
    leaderbaord = f"**:trophy: Top {places} Leaderboard :trophy: **\n"

    # Get the top 10 students
    students = Student.objects.filter(user__groups__name__in=["Experiment_High", "Experiment_Low"]).order_by("-student_total_points")[:places]

    for i in range(len(students)):
        student = students[i]
        discord_id = student.student_discord_id
        total_points = student.student_total_points
        emoji = ":medal:"
        if i == 0: emoji = ":first_place:"
        elif i == 1: emoji = ":second_place:"
        elif i == 2: emoji = ":third_place:"
        leaderbaord += f"\n{i+1}. {emoji} **<@{discord_id}>** - {total_points}"

    return leaderbaord

class CannotSendDiscord(Exception):
    pass
    
def message_channel(channel_id: str, data: dict):
    bot_token = DISCORD_TOKEN
    url = f"https://discord.com/api/v10/channels/{channel_id}/messages"

    try:
        response = requests.post(
            url, 
            headers={
                "Authorization": f"Bot {bot_token}",
            }, 
            json=data)
        
        if response.status_code != 200:
            raise CannotSendDiscord(f"{response.status_code} - {response.content}")
            
    except requests.exceptions.RequestException as e:
        print("Error: ", e)

def message_user(user_id: str, data: dict):
    bot_token = DISCORD_TOKEN
    url = f"https://discord.com/api/v10/users/@me/channels"
    json = {"recipient_id": user_id}

    # Generate DM-channel and send message to this channel
    try:
        response = requests.post(url, json=json, 
                        headers={"Authorization": f"Bot {bot_token}",}
                        )
        if response.status_code != 200:
            print("Error:", response.status_code)

        channel_id = response.json()['id']
        message_channel(channel_id, data)

    except CannotSendDiscord as e:
        print(f"Error sending DM to {user_id}:", e)

    except requests.exceptions.RequestException as e:
        print("Error: ", e)

def generate_badge_alert_message(student: Student, badge: Badge):
    user = student.user
    if (user.groups.filter(name="Experiment_High").exists):
        leaderboard = Student.objects.filter(user__groups__name__in=["Experiment_High", "Experiment_Low"]).order_by("-student_total_points")
        index = list(leaderboard).index(student)
        rank = index + 1
        points_to_next_rank = leaderboard[index - 1].student_total_points - student.student_total_points if rank != 1 else 0

        message = f"Congratulations, {user.first_name}, you just received the badge {badge.badge_name}."
                
        if (rank == 1): 
            message += f"You are currently number {rank} on the leaderboard, amazing work! :partying_face:"

        else:
            message += f"You are currently number {rank} on the leaderboard, and you only need {points_to_next_rank if points_to_next_rank != 0 else 1} more points to rank up! :partying_face:"

        return message
                
        
    else:
        return f"Congratulations, {user.first_name}, you just received the badge {badge.badge_name}. Keep up the good work! :partying_face:"



def alert_students():
    unalerted_badges = HasBadge.objects.filter(alerted = 0)

    for unalerted_badge in unalerted_badges:
        student = unalerted_badge.student
        badge = unalerted_badge.badge

        # Generate message
        message = generate_badge_alert_message(student, badge)
        data = {
            "content": message
        }

        # Alert student and mark HasBadge as alerted
        with transaction.atomic():
            message_user(student.student_discord_id, data)
            HasBadge.objects.filter(student=student, badge=badge).update(alerted=1)
            time.sleep(0.05)

def send_questionnaire(survey_number):
    students = Student.objects.all()

    for student in students:
        data = {
            "content": "Do you have a moment to fill out this survey? The survey is available for three days.",
            "components": [{
                    "type": 1,
                    "components": [
                        {
                            "type": 2,
                            "label": "Start the survey",
                            "style": 1,
                            "custom_id": f"start_survey_{survey_number}"
                        }
                    ]
            }]
        }
        message_user(student.student_discord_id, data)
        time.sleep(0.05)
    Survey.objects.filter(pk=survey_number).update(sent=True)