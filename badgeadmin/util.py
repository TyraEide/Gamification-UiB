from django.db import connection

def run_sql_command(command, params=None):
    with connection.cursor() as cursor:
        cursor.execute(command, params)
        row = cursor.fetchall()

    return row