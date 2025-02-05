import os
import requests
from gamification.models import Student, Badge, HasBadge

def verify_discord_user(username):
    bot_token = os.getenv("DISCORD_TOKEN")
    guild_id = os.getenv("DISCORD_GUILD_ID")
    url = f"https://discord.com/api/v10/guilds/{guild_id}/members"

    try:
        response = requests.get(url, headers={"Authorization": f"Bot {bot_token}"})

        if response.status_code == 200:
            members = response.json()
            for member in members:
                if member["user"]["username"] == username:
                    return member["user"]["id"]
            return ""
        else :
            print("Error:", response.status_code)
            return ""
        
    except requests.exceptions.RequestException as e:
        print("Error: ", e)
        return ""
    
def generate_leaderboard_message(places: int):
    leaderbaord = f"**:trophy: Top {places} Leaderboard :trophy: **\n"

    # Get the top 10 students
    students = Student.objects.order_by("student_total_points")[:places]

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

    
def message_channel(channel_id: str, message: str):
    bot_token = os.getenv("DISCORD_TOKEN")
    url = f"https://discord.com/api/v10/channels/{channel_id}/messages"

    try:
        response = requests.post(
            url, 
            headers={
                "Authorization": f"Bot {bot_token}",
            }, 
            data = {
                "content": message,
            })
        
        if response.status_code != 200:
            print("Error:", response.status_code)
            
    except requests.exceptions.RequestException as e:
        print("Error: ", e)

def alert_students():
    bot_token = os.getenv("DISCORD_TOKEN")
    url = f"https://discord.com/api/v10/users/@me/channels"
    unalerted_badges = HasBadge.objects.filter(alerted = 0)

    for unalerted_badge in unalerted_badges:
        student = unalerted_badge.student
        badge = unalerted_badge.badge

        # Generate message
        student_name = student.user.get_username().split(".")[0].capitalize()
        message = f"Congratulations, {student_name}, you just received the badge {badge.badge_name}. Keep up the good work! :partying_face:"

        # Create DM-channel
        data = {"recipient_id": student.student_discord_id}

        try:
            response = requests.post(url, json=data, 
                          headers={"Authorization": f"Bot {bot_token}",}
                          )
            if response.status_code != 200:
                print("Error:", response.status_code)

            channel_id = response.json()['id']

            message_channel(channel_id, message=message)
            HasBadge.objects.filter(student=student, badge=badge).update(alerted=1)

        except requests.exceptions.RequestException as e:
            print("Error: ", e)