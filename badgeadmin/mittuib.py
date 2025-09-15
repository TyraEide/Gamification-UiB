import requests
import os
from gamification.models import Student, Task, DoneTask
from badgeadmin.settings import COURSE_ID

def print(*args, **kwargs):
    import sys
    import builtins
    builtins.print(*args, **kwargs, file=sys.stderr)

def import_users(enrollment_type: list):
    course_id = COURSE_ID
    authtoken = os.getenv("AUTHTOKEN")
    url = f"https://mitt.uib.no/api/v1/courses/{course_id}/users"

    result = []
    for type in enrollment_type:
        try:
            response = requests.get(
                url, 
                headers={"Authorization": "Bearer " + authtoken},
                params={"enrollment_type": type})

            if response.status_code == 200:
                posts = response.json()
                while "next" in response.links:
                    response = requests.get(response.links["next"]["url"], headers={"Authorization": "Bearer " + authtoken})
                    posts += response.json()
                for p in posts:
                    name = p["name"]
                    sid = p["sis_user_id"]
                    mittuib_id = p["id"]
                    role = type.capitalize()
                    if (not sid):
                        sid = f"TestStudent_{mittuib_id}"
                    if (not mittuib_id):
                        continue
                    result.append(
                        {
                            "name": name,
                            "sid": sid, 
                            "mittuib_id": mittuib_id,
                            "role": role
                        })
            else:
                print("Error:", response.status_code)
                return None
            
        except requests.exceptions.RequestException as e:
            print("Error:", e)
            return None
    return result

def import_events():
    course_id = COURSE_ID
    authtoken = os.getenv("AUTHTOKEN")
    url = f"https://mitt.uib.no/api/v1/calendar_events/"
    
    try:
            response = requests.get(url, headers={"Authorization": "Bearer " + authtoken}, params={"context_codes[]": "course_" + course_id, "all_events": True})

            if response.status_code == 200:
                posts = response.json()
                while "next" in response.links:
                    response = requests.get(response.links["next"]["url"], headers={"Authorization": "Bearer " + authtoken})
                    posts += response.json()
                result = []
                for p in posts:
                    event_name = p["title"]
                    event_start = p["start_at"]
                    event_end = p["end_at"]
                    result.append(
                        {
                            "event_name": event_name, 
                            "event_start": event_start, 
                            "event_end": event_end, 
                        })
                return result
            else:
                print("Error:", response.status_code)
                return []
        
    except requests.exceptions.RequestException as e:
        print("Error:", e)
        return []

def import_tasks():
    course_id = COURSE_ID
    authtoken = os.getenv("AUTHTOKEN")
    url = f"https://mitt.uib.no/api/v1/courses/{course_id}/assignments"
    
    try:
            response = requests.get(url, headers={"Authorization": "Bearer " + authtoken})
            if response.status_code == 200:
                posts = response.json()
                while "next" in response.links:
                    response = requests.get(response.links["next"]["url"], headers={"Authorization": "Bearer " + authtoken})
                    posts += response.json()
                result = []
                for p in posts:
                    task_name = p["name"]
                    task_mittuib_id = p["id"]
                    task_deadline = p["due_at"]
                    if not task_deadline:
                        task_deadline="None"
                    result.append(
                        {
                            "task_name": task_name, 
                            "task_mittuib_id": task_mittuib_id,
                            "task_deadline": task_deadline,
                        })
                return result
            else:
                print("Error:", response.status_code)
                return []
        
    except requests.exceptions.RequestException as e:
        print("Error:", e)
        return []
    
def filter_published_tasks(tasks):
    course_id = COURSE_ID
    authtoken = os.getenv("AUTHTOKEN")
    url = f"https://mitt.uib.no/api/v1/courses/{course_id}/assignments/"

    published_tasks = set()

    try:
        response = requests.get(url, headers={"Authorization": "Bearer " + authtoken})

        if response.status_code == 200:
            posts = response.json()
            while "next" in response.links:
                response = requests.get(response.links["next"]["url"], headers={"Authorization": "Bearer " + authtoken})
                posts += response.json()

            for p in posts:
                if p["published"]:
                    published_tasks.add(str(p["id"]))
        
        else:
            print("response:", response.status_code, response.reason, "with message", response.content.decode())
            return None

    except requests.exceptions.RequestException as e:
        print("Error:", e)
        return None
    
    return published_tasks.intersection(tasks)
    
def register_donetask(students, tasks):
    """
    Gets all submissions from the mitt uib api for a given set of students and tasks (identified with mitt uib id)
    and registers this task as done for the students that have submitted.
    """
    course_id = COURSE_ID
    authtoken = os.getenv("AUTHTOKEN")
    url = f"https://mitt.uib.no/api/v1/courses/{course_id}/students/submissions/"

    # Do not make the api request if there are no students or no tasks
    if (not tasks or not students):
        return

    try:
        published_tasks = filter_published_tasks(tasks)
        response = requests.get(url, headers={"Authorization": "Bearer " + authtoken}, params={"student_ids[]": students, "assignment_ids[]": published_tasks})

        if response.status_code == 200:
            posts = response.json()
            while "next" in response.links:
                response = requests.get(response.links["next"]["url"], headers={"Authorization": "Bearer " + authtoken})
                posts += response.json()

            for p in posts:
                if p["workflow_state"] != "unsubmitted":
                    student_mittuib_id = p["user_id"]
                    task_mittuib_id = p["assignment_id"]

                    if (Student.objects.filter(student_id__mittuib_id=student_mittuib_id).exists()):
                        try:
                            DoneTask.objects.update_or_create(
                                student=Student.objects.get(student_id__mittuib_id=student_mittuib_id), 
                                task=Task.objects.get(task_mittuib_id=task_mittuib_id),
                                defaults={
                                "score": p["score"],
                                }
                            )
                        except Student.DoesNotExist as e:
                            print(f"Error on task {task_mittuib_id} and student {student_mittuib_id}:", e)
                            continue
                        except Task.DoesNotExist as e:
                            print(f"All tasks: {tasks}\nPublished tasks: {published_tasks}\nError on task {task_mittuib_id} and student {student_mittuib_id}:", e)
                            continue
        else:
            print("response:", response.status_code, response.reason, "with message", response.content.decode())
            return None
        
    except requests.exceptions.RequestException as e:
        print("Error:", e)
        return None
