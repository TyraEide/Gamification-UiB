from django.contrib.auth.models import Group, Permission
from django.db import transaction

def initialize_groups(sender, **kwargs):
    try:
        no_discord_group, _ = Group.objects.get_or_create(name="NoDiscord")
    except Exception as e:
        raise Exception(f"Could not create group NoDiscord: {e}")

    try:
        with transaction.atomic():
            student_group, _ = Group.objects.get_or_create(name="Student")
            if _:
                permissions = {
                    Permission.objects.get(name="Can view badge"),
                    Permission.objects.get(name="Can view event"),
                    Permission.objects.get(name="Can view task"),
                }

                student_group.permissions.add(*permissions)
    except Exception as e:
        raise Exception(f"Could not create group Student: {e}")
