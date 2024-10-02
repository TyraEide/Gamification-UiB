import requests
import os
from dotenv import load_dotenv

def get_posts():
    load_dotenv()
    # Define the API endpoint URL
    course_id = '33095'
    url = 'https://mitt.uib.no/api/v1/courses/'

    try:
        # Make a GET request to the API endpoint using requests.get()
        response = requests.get(url, headers={'Authorization': 'Bearer ' + os.environ.get('AUTHTOKEN')})

        # Check if the request was successful (status code 200)
        if response.status_code == 200:
            posts = response.json()
            while 'next' in response.links:
                response = requests.get(response.links['next']['url'], headers={'Authorization': 'Bearer ' + os.environ.get('AUTHTOKEN')})
                posts += response.json()
            for p in posts:
                print(p.get('name'), p.get('id'))
            return posts
        else:
            print('Error:', response.status_code)
            return None
        
    except requests.exceptions.RequestException as e:
    
        # Handle any network-related errors or exceptions
        print('Error:', e)
        return None

get_posts()