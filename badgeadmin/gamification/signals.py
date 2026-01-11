
from gamification.models import HasAttended, HasBadge, Badge, Setting
from django.db.models import F
from django.dispatch import receiver
from django.db.models.signals import pre_delete, post_save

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
    Badge.objects.filter(badge_ordering__gt=instance.badge_ordering).update(badge_ordering=F("badge_ordering") - 1)

# @receiver(post_save, sender=Setting)
# def toggle_on(sender, instance: Setting, **kwargs):
    