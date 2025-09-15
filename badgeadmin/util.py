from django.db import connection

def run_select_students(command, params=None):
    try:
        with connection.cursor() as cursor:
            cursor.execute(command, params)
            row = cursor.fetchall()

    except Exception as e:
        print(f"Error in parsing the badge requirement code defined as {command}:", e)
        return []

    return row

from itsdangerous import URLSafeTimedSerializer
from django.conf import settings
from django.urls import reverse

def generate_timed_relative_url(viewname, pk, activation_datetime):
    serializer = URLSafeTimedSerializer(settings.SECRET_KEY)
    token = serializer.dumps({"pk": pk, "activation_datetime": activation_datetime})
    url = reverse(viewname, kwargs={'token': token})
    return url