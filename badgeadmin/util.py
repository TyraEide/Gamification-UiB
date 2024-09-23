from django.db import connection

def run_select_students(command, params=None):
    with connection.cursor() as cursor:
        cursor.execute(command, params)
        row = cursor.fetchall()

    return row