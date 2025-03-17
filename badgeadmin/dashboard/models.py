from django.db import models

# Create your models here.
class Feedback(models.Model):
    title = models.TextField(max_length=50)
    message = models.TextField(max_length=1500)
