from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from gamification.models import StaffRole, Student, HasAttended, HasBadge, Badge, Setting
from gamification.apps import GamificationConfig
from django.db import transaction
from django.db.models import F
from django.apps import apps
from django.dispatch import receiver
from django.db.models.signals import pre_delete, post_migrate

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
