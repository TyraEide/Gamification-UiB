from django.db import connection

def run_sql_command(self, command, params):
    with connection.cursor() as cursor:
        cursor.execute(command, params)
        row = cursor.fetchone()

    return row