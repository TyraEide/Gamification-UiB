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
            "StudentID": {"add", "view", "import"},
            "StaffRole": {"view"},
            "StaffID": {"add", "view", "import"}, 
        },
        "TA": {
            "Badge": {"view"},
            "Event": {"add", "view", "generate_qr_code_for"},
            "Task": {"view"},
            "Student": {"add", "change", "view"},
            "StudentID": {"add", "view"},
        }
    }
    
    def ready(self):
        from .signals import initialize_groups, create_staff_roles
        def wrap_initialize_groups(sender, **kwargs):
            kwargs.update(groups = self.groups)
            initialize_groups(sender, **kwargs)
        
        def wrap_create_staff_roles(sender, **kwargs):
            kwargs.update(staff_roles = self.staff_roles)
            create_staff_roles(sender, **kwargs)

        post_migrate.connect(wrap_initialize_groups, sender=self)
        post_migrate.connect(wrap_create_staff_roles, sender=self)