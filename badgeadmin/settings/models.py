from django.db import models

# Create your models here.
class DiscordSetting(models.Model):
    on = models.BooleanField(default=True)