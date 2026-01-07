from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from gamification.models import StaffRole, Student, HasAttended, HasBadge, Badge, Setting
from gamification.apps import GamificationConfig
from django.db import transaction
from django.db.models import F
from django.apps import apps
from django.dispatch import receiver
from django.db.models.signals import pre_delete

@receiver(pre_delete, sender=Student)
def delete_students(sender, instance: Student, **kwargs):
        with transaction.atomic():
            no_discord_group = Group.objects.get(name="NoDiscord")
            student_group = Group.objects.get(name="Student")
            experiment_groups = Group.objects.filter(name__contains="Experiment")
            instance.user.groups.add(no_discord_group)
            instance.user.groups.remove(student_group)
            for group in experiment_groups:
                instance.user.groups.remove(group)

@receiver(pre_delete, sender=HasAttended)
def delete_attendance(sender, instance: HasAttended, **kwargs):
    points = instance.event.event_type.type_points
    instance.student.subtract_points(points)

@receiver(pre_delete, sender=HasBadge)
def delete_has_badge(sender, instance: HasBadge, **kwargs):
    points = instance.badge.badge_points
    instance.student.subtract_points(points)

@receiver(pre_delete, sender=Badge)
def delete_badge(sender, instance: Badge, **kwargs):
    Badge.objects.filter(badge_ordering__gt=instance.badge_ordering, high_control=instance.high_control).update(badge_ordering=F("badge_ordering") - 1)



def initialize_groups(sender, **kwargs):
    """
    Initializes groups passed in kwargs as groups. The group should be passed as a dictionary containing group names linked to
    a dictionary of model names linked to specific group permissions for this model. 
    
    Example:

    groups = {
        "group1": {
            "model1": {"perm1", "perm2"},
            "model2": {"perm1"}
            },
        "group2": {}
    }

    The permission ALL can be included for a model to signify that all permissions of this model applies to the group.

    Example:

    {
        "group1": {
            "model1": {"ALL"}   
        }
    }
    """
    groups = kwargs.get("groups")
    for group_name, info in groups.items():
        try:
            with transaction.atomic():
                group, _ = Group.objects.get_or_create(name=group_name)
                if _:
                    for model_name, perms in info.items():
                        model = apps.get_model(GamificationConfig.name, model_name)
                        content_type = ContentType.objects.get_for_model(model)
                        for perm in perms:
                            if perm == "ALL":
                                group_perms = Permission.objects.filter(content_type=content_type)
                                
                            else:
                                group_perms = Permission.objects.filter(content_type=content_type, codename=f"{perm}_{model_name.lower()}")  
                            group.permissions.add(*group_perms)
        except Exception as e:
            raise Exception(f"Could not create groups {group_name}: {e}")

def create_staff_roles(sender, **kwargs):
    """
    Creates gamification.models.StaffRole objects for the roles passed as staff_roles in kwargs.
    
    Example:

    staff_roles = {
        "role1",
        "role2"
    }
    """
    staff_roles = kwargs.get("staff_roles")
    for role_name in staff_roles:
        StaffRole.objects.get_or_create(role=role_name)

def initialize_settings(sender, **kwargs):
    settings = kwargs.get("settings")
    for setting in settings:
        name = setting.get("name")
        description = setting.get("description")
        on = setting.get("on")
        Setting.objects.get_or_create(name=name, description=description, on=on)