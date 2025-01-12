from django.apps import AppConfig
from django.db.models.signals import post_migrate


class GamificationConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'gamification'
    staff_roles = {
        "Teacher",
        "Ta",
    }
    groups = {
        "NoDiscord": {}, 
        "Student": {
            "Badge": {"view"},
            "Event": {"view"},
            "Task": {"view"},
        },
        "Teacher": {
            "Badge": {"ALL"},
            "Event": {"ALL"},
            "EventType": {"ALL"},
            "Task": {"ALL"},
            "Student": {"add", "change", "view"},
            "StudentID": {"add", "view"},
            "StaffRole": {"view"},
            "StaffID": {"view"},
        },
        "TA": {
            "Badge": {"view"},
            "Event": {"add", "view"},
            "Task": {"view"},
            "Student": {"add", "change", "view"},
            "StudentID": {"add", "view"},
        }
    }
    
    def ready(self):
        from .signals import initialize_groups, create_staff_roles
        post_migrate.connect(initialize_groups, sender=self)
        post_migrate.connect(create_staff_roles, sender=self)