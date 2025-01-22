import os
import requests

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
    
def message_server():
    bot_token = os.getenv("DISCORD_TOKEN")
    channel_id = os.getenv("DISCORD_CHANNEL_ID")
    url = f"https://discord.com/api/v10/channels/{channel_id}/messages"

    try:
        response = requests.post(
            url, 
            headers={
                "Authorization": f"Bot {bot_token}",
            }, 
            json = {
                "content": "Hello!",
            })
        
        if response.status_code == 200:
            pass
        else :
            print("Error:", response.status_code)
            
    except requests.exceptions.RequestException as e:
        print("Error: ", e)

message_server()