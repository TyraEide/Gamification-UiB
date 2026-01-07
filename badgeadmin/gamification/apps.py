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
        "Student": {},
        "Experiment_Control" : {},
        "Experiment_Low": {
            "Badge": {"view"},
            "Event": {"view"},
            "Task": {"view"},
        },
        "Experiment_High": {
            "Badge": {"view", "view_high_control"},
            "Event": {"view"},
            "Task": {"view"},
        },
        "Teacher": {
            "Badge": {"ALL"},
            "Event": {"ALL"},
            "EventType": {"ALL"},
            "Task": {"ALL"},
            "Student": {"ALL"},
            "StudentID": {"ALL"},
            "StaffRole": {"view"},
            "StaffID": {"ALL"},
            "HasAttended": {"ALL"},
            "HasBadge": {"view"},
            "DoneTask": {"ALL"},
        },
        "Ta": {
            "Badge": {"view", "view_high_control"},
            "Event": {"ALL"},
            "EventType": {"ALL"},
            "Task": {"view"},
            "Student": {"ALL"},
            "StudentID": {"view", "add", "change", "delete"},
            "StaffRole": {"view"},
            "StaffID": {"view"},
            "HasAttended": {"ALL"},
            "HasBadge": {"view"},
            "DoneTask": {"view"},
        }
    }
    settings = [
        {
            "name": "discord",
            "description": 
                """
                Lets student input their Discord id for Discord integration. 
                Discord functions require the Discord bot and server environment variables to be set.
                """,
            "on": True
        }
    ]
    
    def ready(self):
        from .signals import initialize_groups, create_staff_roles, initialize_settings
        def wrap_initialize_groups(sender, **kwargs):
            kwargs.update(groups = self.groups)
            initialize_groups(sender, **kwargs)
        
        def wrap_create_staff_roles(sender, **kwargs):
            kwargs.update(staff_roles = self.staff_roles)
            create_staff_roles(sender, **kwargs)

        def wrap_initialize_settings(sender, **kwargs):
            kwargs.update(settings=self.settings)
            initialize_settings(sender, **kwargs)

        post_migrate.connect(wrap_initialize_groups, sender=self)
        post_migrate.connect(wrap_create_staff_roles, sender=self)
        post_migrate.connect(wrap_initialize_settings, sender=self)