from django.db import connection

def run_select_students(command, params=None):
    with connection.cursor() as cursor:
        cursor.execute(command, params)
        row = cursor.fetchall()

    return row

from itsdangerous import URLSafeTimedSerializer
from django.conf import settings
from django.urls import reverse

def generate_timed_relative_url(viewname, pk, activation_time):
    serializer = URLSafeTimedSerializer(settings.SECRET_KEY)
    token = serializer.dumps({"pk": pk, "activation_time": activation_time})
    url = reverse(viewname, kwargs={'token': token})
    return url