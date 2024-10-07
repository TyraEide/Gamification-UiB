from django.db import models

# Create your models here.
class Badge(models.Model):
    badge_name = models.CharField(max_length=200)
    badge_points = models.IntegerField()
    badge_description = models.CharField(max_length=200)
    badge_req_code = models.CharField(max_length=200, blank=True, null=False)

    def __str__(self):
        return self.badge_name
    
class Student(models.Model):
    student_sid = models.CharField(max_length=16, primary_key=True)
    student_mittuibid = models.CharField(max_length=16, blank=True, null=True)
    student_discordid = models.CharField(max_length=32, blank=True, null=True)
    student_total_points = models.IntegerField(default=0)

    def __str__(self):
        return self.student_sid
    
class HasBadge(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.student}_{self.badge}"
    
    class Meta:
        unique_together = ("student", "badge")
    
#TODO: Should you be able to create badges for a task that isn't registered in mitt yet?
class Task(models.Model):
    task_name = models.CharField(max_length=200, unique=True)
    task_mittuibid = models.CharField(max_length=16, blank=True, null=True)
    
    def __str__(self):
        return self.task_name
    
class TaskStatus(models.Model):
    status_name = models.CharField(max_length=200)

    def __str__(self):
        return self.status_name
    
class DoneTask(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    status = models.ForeignKey(TaskStatus, on_delete=models.RESTRICT, blank=True, null=True)
    score = models.IntegerField(blank=True, null=True)

    def __str__(self):
        return f"{self.student}_{self.task}"
    
    class Meta:
        unique_together = ("task", "student")

class EventType(models.Model):
    event_name = models.CharField(max_length=200)
    

    def __str__(self):
        return self.event_name
    
class HasAttended(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    event = models.ForeignKey(EventType, on_delete=models.RESTRICT)
    timestamp = models.DateTimeField()

    def __str__(self):
        return f"{self.student}_{self.event}_{self.timestamp}"

# This class is filled by the Discord bot.
# Should the bot only store message events 
class DiscordMessageEvent():
    student_id = models.ForeignKey(Student, on_delete=models.CASCADE)


# This class gets filled by the Discord bot.
# class DiscordPostEvent(models.Model):
#     student_discordid
#     event_type
#     timestamp
#     channel_id




