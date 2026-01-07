from django.db import models

# Create your models here.
class Setting(models.Model):
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=200)
    on = models.BooleanField(default=True)

    def __str__(self):
        return self.name