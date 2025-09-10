from django.db.models.signals import post_save
from django.dispatch import receiver
from monitoring.models import DiscordMessage

@receiver(post_save, sender=DiscordMessage)
def update_points_on_discord_message(sender: DiscordMessage, instance: DiscordMessage, created):
    print("Signal!")
    if not created:
        last_value = sender.objects.get(pk=instance.pk)
        # Add or subtract point for message upon changing the gave point status
        if (last_value.gave_point != instance.gave_point):
            if (instance.gave_point):
                instance.student.add_points(1)
            else:
                instance.student.subtract_points(1)
    # Add point for message upon creation if message should give point
    else:
        if (instance.gave_point):
                instance.student.add_points(1)
