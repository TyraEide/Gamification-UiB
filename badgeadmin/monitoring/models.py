from django.db import models
from gamification.models import Student

# Create your models here.
class DiscordMessage(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    timestamp = models.DateTimeField()
    character_count = models.IntegerField()
    gave_point = models.BooleanField()

class PageAccess(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    page = models.CharField(max_length=50)
    timestamp = models.DateTimeField()