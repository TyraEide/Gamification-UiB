from django.db import models

# Create your models here.
class Feedback(models.Model):
    message = models.TextField(max_length=1500)
