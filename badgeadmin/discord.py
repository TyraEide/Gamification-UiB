import os
import requests
from gamification.models import Student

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

    
def share_leaderboard(places: int):
    bot_token = os.getenv("DISCORD_TOKEN")
    channel_id = os.getenv("DISCORD_CHANNEL_ID")
    url = f"https://discord.com/api/v10/channels/{channel_id}/messages"
    leaderboard = generate_leaderboard_message(places)

    try:
        response = requests.post(
            url, 
            headers={
                "Authorization": f"Bot {bot_token}",
            }, 
            json = {
                "content": leaderboard,
            })
        
        if response.status_code == 200:
            pass
        else :
            print("Error:", response.status_code)
            
    except requests.exceptions.RequestException as e:
        print("Error: ", e)