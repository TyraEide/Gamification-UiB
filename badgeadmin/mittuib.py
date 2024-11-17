import requests
import os
from dotenv import load_dotenv
from gamification.models import Student, Task, DoneTask, Event
from dateutil.rrule import rrulestr
from dateutil import parser
from django.utils.dateparse import parse_datetime

def import_studentids():
    load_dotenv()
    
    course_id = os.environ.get('COURSE_ID')
    authtoken = os.environ.get('AUTHTOKEN')

    url = f'https://mitt.uib.no/api/v1/courses/{course_id}/students'

    try:
        # Make a GET request to the API endpoint using requests.get()
        response = requests.get(url, headers={'Authorization': 'Bearer ' + authtoken})

        # Check if the request was successful (status code 200)
        if response.status_code == 200:
            posts = response.json()
            while 'next' in response.links:
                response = requests.get(response.links['next']['url'], headers={'Authorization': 'Bearer ' + authtoken})
                posts += response.json()
            result = []
            for p in posts:
                sid = p['sis_user_id']
                mittuib_id = p['id']
                if (not sid):
                    sid = f"TestStudent_{mittuib_id}"
                if (not mittuib_id):
                    continue
                result.append(
                    {
                        "sid": sid, 
                        "mittuib_id": mittuib_id
                    })
            return result
        else:
            print('Error:', response.status_code)
            return None
        
    except requests.exceptions.RequestException as e:
    
        # Handle any network-related errors or exceptions
        print('Error:', e)
        return None
    
def register_donetask():
    load_dotenv()

    course_id = os.environ.get('COURSE_ID')
    authtoken = os.environ.get('AUTHTOKEN')

    try:
            url = f'https://mitt.uib.no/api/v1/courses/{course_id}/students/submissions/'
            # Make a GET request to the API endpoint using requests.get()
            response = requests.get(url, headers={'Authorization': 'Bearer ' + authtoken}, params={'student_ids': "all"})

            # Check if the request was successful (status code 200)
            if response.status_code == 200:
                posts = response.json()
                while 'next' in response.links:
                    response = requests.get(response.links['next']['url'], headers={'Authorization': 'Bearer ' + authtoken})
                    posts += response.json()

                for p in posts:
                    student_mittuibid = p['user_id']
                    task_mittuibid = p['assignment_id']

                    if p['workflow_state'] != 'unsubmitted':
                        try:
                            DoneTask.objects.update_or_create(
                                student=Student.objects.get(student_id__mittuib_id=student_mittuibid), 
                                task=Task.objects.get(task_mittuibid=task_mittuibid),
                                defaults={
                                'score': p['score']
                                }
                            )
                        except Student.DoesNotExist as e:
                            print('Error:', e)
                            continue
                        except Task.DoesNotExist as e:
                            print('Error:', e)
                            continue
            else:
                print('Error:', response.status_code)
                return None
        
    except requests.exceptions.RequestException as e:
    
        # Handle any network-related errors or exceptions
        print('Error:', e)
        return None

def import_events():
    load_dotenv()
    
    course_id = os.environ.get('COURSE_ID')
    authtoken = os.environ.get('AUTHTOKEN')

    if (course_id == None):
        raise TypeError("Nothing loaded.")


    try:
            url = f'https://mitt.uib.no/api/v1/calendar_events/'
            # Make a GET request to the API endpoint using requests.get()
            response = requests.get(url, headers={'Authorization': 'Bearer ' + authtoken}, params={'context_codes[]': 'course_' + course_id, 'all_events': True})

            # Check if the request was successful (status code 200)
            if response.status_code == 200:
                posts = response.json()
                while 'next' in response.links:
                    response = requests.get(response.links['next']['url'], headers={'Authorization': 'Bearer ' + authtoken})
                    posts += response.json()
                result = []
                for p in posts:
                    event_name = p['title']
                    event_start = p['start_at']
                    event_end = p['end_at']
                    result.append(
                        {
                            "event_name": event_name, 
                            "event_start": event_start, 
                            "event_end": event_end, 
                        })
                return result
            else:
                print('Error:', response.status_code)
                return None
        
    except requests.exceptions.RequestException as e:
    
        # Handle any network-related errors or exceptions
        print('Error:', e)
        return None
