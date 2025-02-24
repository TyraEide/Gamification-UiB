from django.db import models, transaction
from django.db.models import UniqueConstraint, F
from django.contrib.auth.models import Group, User

# Create your models here.
class Badge(models.Model):
    badge_name = models.CharField(max_length=200)
    badge_points = models.IntegerField()
    badge_description = models.CharField(max_length=200)
    badge_req_code = models.CharField(max_length=200, blank=True, null=False)

    def __str__(self):
        return self.badge_name
    
class StaffRole(models.Model):
    role = models.CharField(max_length=16, primary_key=True)

    def __str__(self):
        return self.role

class StaffID(models.Model):
    sid = models.CharField(max_length=16, primary_key=True)
    role = models.ForeignKey(StaffRole, on_delete=models.RESTRICT)

    def __str__(self):
        return self.sid
    
    class Meta:
        permissions = [
            ("import_staffid", "Can import staff id from MittUiB")
        ]

class StudentID(models.Model):
    sid = models.CharField(max_length=16, primary_key=True)
    mittuib_id = models.CharField(max_length=16)

    def __str__(self):
        return self.sid
    
    class Meta:
        permissions = [
            ("import_studentid", "Can import student id from MittUiB")
        ]

class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    student_id = models.OneToOneField(StudentID, on_delete=models.CASCADE, primary_key=True)
    student_discord_id = models.CharField(max_length=32)
    student_total_points = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.student_id}"
    
    def save(self, *args, **kwargs):
        try:
            with transaction.atomic():
                super(Student, self).save(*args, **kwargs)
                no_discord_group = Group.objects.get(name="NoDiscord")
                student_group = Group.objects.get(name="Student")
                self.user.groups.remove(no_discord_group)
                self.user.groups.add(student_group)
        except Exception as e:
            raise Exception(f"Could not save object: {e}")

    def delete(self, using = ..., keep_parents = ...):
        try:
            with transaction.atomic():
                no_discord_group = Group.objects.get(name="NoDiscord")
                student_group = Group.objects.get(name="Student")
                self.user.groups.add(no_discord_group)
                self.user.groups.remove(student_group)
                super(Student, self).delete(using, keep_parents)
        except Exception as e:
            raise Exception(f"Could not delete object: {e}")
    
class HasBadge(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE)
    alerted = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.student}_{self.badge}"
    
    def save(self, *args, **kwargs):
        try:
            with transaction.atomic():
                super(HasBadge, self).save(*args, **kwargs)
                Student.objects.filter(student_id=self.student.student_id).update(student_total_points=F("student_total_points") + self.badge.badge_points)
        except Exception as e:
            raise Exception(f"Could not save object: {e}")
    
    class Meta:
        UniqueConstraint(fields=['student', 'badge'], name='take_badge_once')
    
#TODO: Should you be able to create badges for a task that isn't registered in mitt yet?
class Task(models.Model):
    task_name = models.CharField(max_length=200, unique=True)
    task_mittuib_id = models.CharField(max_length=16, blank=True, null=True)
    
    def __str__(self):
        return self.task_name
    
    class Meta:
        permissions = [
            ("import_task", "Can import task from MittUiB")
        ]
    
class DoneTask(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    score = models.IntegerField(blank=True, null=True)

    def __str__(self):
        return f"{self.student}_{self.task}"
    
    class Meta:
        UniqueConstraint(fields=['task', 'student'], name='do_task_once')

class EventType(models.Model):
    type_name = models.CharField(max_length=200)
    
    def __str__(self):
        return self.type_name
    
class Event(models.Model):
    event_name = models.CharField(max_length=32)
    event_start = models.DateTimeField()
    event_end = models.DateTimeField()
    event_type = models.ForeignKey(EventType, on_delete=models.RESTRICT)

    def __str__(self):
        return self.event_name
    
    class Meta:
        UniqueConstraint(fields=['event_name', 'event_start', 'event_end'], name='unique_event')
        permissions = [
            ("import_event", "Can import event from MittUiB"),
            ("create_qr_code_for_event", "Can create qr code for registering for event"),
        ]

class HasAttended(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    event = models.ForeignKey(Event, on_delete=models.RESTRICT)
    timestamp = models.DateTimeField()

    def __str__(self):
        return f"{self.student}_{self.event}_{self.timestamp}"