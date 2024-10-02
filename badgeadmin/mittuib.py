import requests
import os
from dotenv import load_dotenv
from badges.models import Student

def add_allstudents_to_database():
    load_dotenv()
    # Define the API endpoint URL
    course_id = '33095'
    url = f'https://mitt.uib.no/api/v1/courses/{course_id}/users'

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
                student_sid = p['sis_user_id']
                student_mittuibid = p['id']
                Student.objects.get_or_create(student_sid=student_sid, student_mittuibid=student_mittuibid)
            return posts
        else:
            print('Error:', response.status_code)
            return None
        
    except requests.exceptions.RequestException as e:
    
        # Handle any network-related errors or exceptions
        print('Error:', e)
        return None
    
add_allstudents_to_database()