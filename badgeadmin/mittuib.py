import requests
import os
from dotenv import load_dotenv
from badges.models import Student, Task, DoneTask, TaskStatus

def register_students():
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
    
def register_donetask():
    load_dotenv()

    course_id = os.environ.get('COURSE_ID')
    authtoken = os.environ.get('AUTHTOKEN')

    student_ids = Student.objects.values_list('student_mittuibid', flat=True)
    assignment_ids = Task.objects.values_list('task_mittuibid', flat=True)

    print(student_ids)
    print(assignment_ids)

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
                    print(p['assignment_id'])
                    student_mittuibid = p['user_id']

                    try:
                        DoneTask.objects.get_or_create(
                            student=Student.objects.get(student_mittuibid=student_mittuibid), 
                            task=Task.objects.get(task_mittuibid=p['assignment_id']), 
                            status=TaskStatus.objects.get(status_name='Levert')
                        )
                    except Student.DoesNotExist as e:
                        print('Error:', e)
                        continue
                    except Task.DoesNotExist as e:
                        print('Error', e)
                        continue
            else:
                print('Error:', response.status_code)
                return None
        
    except requests.exceptions.RequestException as e:
    
        # Handle any network-related errors or exceptions
        print('Error:', e)
        return None

