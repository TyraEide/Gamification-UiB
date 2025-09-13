from django.db import models
from gamification.models import Student
from django.utils import timezone
from django.core.exceptions import ValidationError

# Create your models here.
class AnswerType(models.Model):
    type_name = models.CharField(max_length=200, unique=True)
    type_alternatives = models.CharField(max_length=100, unique=True)
    type_description = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return self.type_name

class Question(models.Model):
    question_description = models.CharField(max_length=500, unique=True)
    answer_type = models.ForeignKey(AnswerType, on_delete=models.RESTRICT)
    included = models.BooleanField(default=True) # In case the question is to be excluded from further questionnaires

    def __str__(self):
        return f"{self.question_description} ({self.answer_type})"
    
class Survey(models.Model):
    scheduled_time = models.DateTimeField()
    sent = models.BooleanField(default=False)

    def __str__(self):
        return f"survey_{self.pk}"
    
    def clean(self):
        # Should not be able to schedule surveys in the past
        if (self.scheduled_time < timezone.now()):
            raise ValidationError({
                "scheduled_time": "Cannot schedule events for a time that has passed."
            })

    
class Answer(models.Model):
    question = models.ForeignKey(Question, on_delete=models.RESTRICT)
    answer = models.CharField(max_length=2000)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    survey = models.ForeignKey(Survey, on_delete=models.RESTRICT)

    def __str__(self):
        return f"{self.student}_{self.question}_{self.survey}"
    
class HasResponded(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    survey = models.ForeignKey(Survey, on_delete=models.RESTRICT)
    timestamp = models.DateTimeField()