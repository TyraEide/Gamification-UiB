from django.db import models, transaction
from django.db.models import UniqueConstraint, F
from django.contrib.auth.models import User, Group, Permission
from django.core.exceptions import ValidationError
from django.contrib.contenttypes.models import ContentType
from gamification.management.config.group_defaults import GROUP_DEFAULT_PERMISSIONS
from django.apps import apps
from gamification.apps import GamificationConfig



# Create your models here.
class Badge(models.Model):
    badge_name = models.CharField(max_length=200, unique=True)
    badge_points = models.IntegerField()
    badge_description = models.CharField(max_length=200)
    # To be removed once definition is implemented
    badge_req_code = models.CharField(max_length=1000, blank=True, null=False)
    badge_ordering = models.IntegerField(default=0)
    badge_requirement = models.JSONField(default=list, blank=True, null=True)

    def __str__(self):
        return self.badge_name
    
    def clean(self, *args, **kwargs):
        errors = {}
        # Should not be able to change a badge someone has already taken
        if self.pk:
            has_badges = HasBadge.objects.filter(badge=self)
            if has_badges.exists():
                # Compare old and new badge to check for modification
                old_badge = has_badges.first().badge
                
                if (old_badge.badge_points != self.badge_points):
                    errors["badge_points"] = "Cannot modify points of a badge that has already been awarded."
                if (old_badge.badge_req_code != self.badge_req_code):
                    errors["badge_req_code"] = "Cannot modify requirements of a badge that has already been awarded."
        if errors:
            raise ValidationError(errors)
    
    def _adjust_ordering_on_add(self):
        badge_in_place = Badge.objects.filter(badge_ordering=self.badge_ordering)
        if not badge_in_place:
            return
        Badge.objects.filter(badge_ordering__gte=self.badge_ordering).exclude(pk=self.pk).update(badge_ordering=F("badge_ordering") + 1)

    def _adjust_ordering_on_change(self):
        old_ordering = Badge.objects.get(pk=self.pk).badge_ordering
        if self.badge_ordering == old_ordering:
            return
        
        badge_in_place = Badge.objects.filter(badge_ordering=self.badge_ordering)
        if not badge_in_place:
            return
        if self.badge_ordering < old_ordering:
            Badge.objects.filter(badge_ordering__gte=self.badge_ordering, badge_ordering__lt=old_ordering).exclude(pk=self.pk).update(badge_ordering=F("badge_ordering") + 1)
        else:
            Badge.objects.filter(badge_ordering__lte=self.badge_ordering, badge_ordering__gt=old_ordering).exclude(pk=self.pk).update(badge_ordering=F("badge_ordering") - 1)

    def save(self, *args, **kwargs):
        try:
            with transaction.atomic():
                if self.pk:
                    self._adjust_ordering_on_change()
                else:
                    self._adjust_ordering_on_add()
                super().save(*args, **kwargs)
        
        except Exception as e:
            raise Exception(f"Could not save object: {e}")

    
class StaffRole(models.Model):
    role = models.CharField(max_length=16, unique=True)

    def __str__(self):
        return self.role

class StaffID(models.Model):
    sid = models.CharField(max_length=16, unique=True)
    role = models.ForeignKey(StaffRole, on_delete=models.RESTRICT)

    def __str__(self):
        return self.sid
    
    class Meta:
        permissions = [
            ("import_staffid", "Can import staff id from MittUiB")
        ]

class StudentID(models.Model):
    sid = models.CharField(max_length=16, unique=True)
    mittuib_id = models.CharField(max_length=16, unique=True)

    def __str__(self):
        return self.sid
    
    class Meta:
        permissions = [
            ("import_studentid", "Can import student id from MittUiB")
        ]

class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    student_id = models.OneToOneField(StudentID, on_delete=models.CASCADE)
    student_discord_id = models.CharField(max_length=32, unique=True, null=True, blank=True)
    student_total_points = models.IntegerField(default=0)
    last_message_time = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.username}"
        
    def add_points(self, points):
        self.student_total_points += points
        self.save()

    def subtract_points(self, points):
        self.student_total_points -= points
        if (self.student_total_points < 0):
            self.student_total_points = 0
        self.save()
    
class HasBadge(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(null=False)
    alerted = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.student}_{self.badge}"
    
    def save(self, *args, **kwargs):
            try:
                with transaction.atomic():
                    if (not self.pk):
                        Student.objects.get(student_id=self.student.student_id).add_points(self.badge.badge_points)
                    super(HasBadge, self).save(*args, **kwargs)
            except Exception as e:
                raise Exception(f"Could not save object: {e}")
    
    class Meta:
        constraints = [
            UniqueConstraint(fields=['student', 'badge'], name='take_badge_once')
        ]
    
class Task(models.Model):
    task_name = models.CharField(max_length=200, unique=True)
    task_mittuib_id = models.CharField(max_length=16, unique=True)
    task_deadline = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return self.task_name
    
    class Meta:
        permissions = [
            ("import_task", "Can import task from MittUiB")
        ]

    def clean(self, *args, **kwargs):
        # Should not be able to change a badge someone has already taken
        if self.pk:
            done_tasks = DoneTask.objects.filter(task=self)
            if done_tasks.exists():
                # Compare old and new badge to check for modification
                old_task = done_tasks.first().task
                if (old_task.task_mittuib_id != self.task_mittuib_id):
                    raise ValidationError({
                        "task_mittuib_id": "Cannot modify the mittuib id of a task that has already been completed by students."
                    })

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
    
class DoneTask(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    score = models.IntegerField(blank=True, null=True)

    def __str__(self):
        return f"{self.student}_{self.task}"
    
    class Meta:
        constraints = [
            UniqueConstraint(fields=['task', 'student'], name='do_task_once')
        ]

class EventType(models.Model):
    type_name = models.CharField(max_length=200, unique=True)
    type_points = models.IntegerField()
    
    def __str__(self):
        return self.type_name
    
    def clean(self, *args, **kwargs):
        # Should not be able to change a badge someone has already taken
        if self.pk:
            has_attendeds = HasAttended.objects.filter(event__event_type=self)
            if has_attendeds.exists():
                # Compare old and new badge to check for modification
                old_event_type = has_attendeds.first().event.event_type
                if (old_event_type.type_points != self.type_points):
                    raise ValidationError({
                        "type_points": "Cannot modify points of an event type that students have already attended."
                    })

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
    
class Event(models.Model):
    event_name = models.CharField(max_length=200)
    event_start = models.DateTimeField()
    event_end = models.DateTimeField()
    event_type = models.ForeignKey(EventType, on_delete=models.RESTRICT)

    def __str__(self):
        return self.event_name
    
    class Meta:
        constraints = [
            UniqueConstraint(fields=['event_name', 'event_start', 'event_end'], name='unique_event')
        ]
        permissions = [
            ("import_event", "Can import event from MittUiB"),
            ("create_qr_code_for_event", "Can create qr code for registering for event"),
        ]
    
    def clean(self, *args, **kwargs):
        # Should not be able to change a badge someone has already taken
        if self.pk:
            has_attendeds = HasAttended.objects.filter(event=self)
            if has_attendeds.exists():
                # Compare old and new badge to check for modification
                old_event = has_attendeds.first().event
                if (old_event.event_type != self.event_type):
                    raise ValidationError({
                        "event_type": "Cannot modify type of an event that students have already attended."
                    })

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

class HasAttended(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    timestamp = models.DateTimeField()

    def __str__(self):
        return f"{self.student}_{self.event}_{self.timestamp}"

    def save(self, *args, **kwargs):
        try:
            with transaction.atomic():
                if (not self.pk):
                    self.student.add_points(self.event.event_type.type_points)
                super(HasAttended, self).save(*args, **kwargs)
        except Exception as e:
            raise Exception(f"Could not save object: {e}")
    
    class Meta:
        constraints = [
            UniqueConstraint(fields=["student", "event"], name="Attend_event_once")
        ]

class Setting(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.CharField(max_length=500)
    on = models.BooleanField(default=True)

    def clean(self, *args, **kwargs):
        # Extra security layer to ensure that a user cannot change name or description of setting
        errors = {}
        if self.pk:
            old_setting = Setting.objects.get(pk=self.pk)
            if (old_setting.name != self.name):
                errors["name"] = "Cannot modify name of a setting."
            if (old_setting.description != self.description):
                errors["description"] = "Cannot modify description of a setting."
        
        raise ValidationError(errors)

    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        toggled_models = {sp.content_type for sp in SettingPermission.objects.filter(setting=self)}

        # Set permissions to default when turning on
        if self.on:
            with transaction.atomic():
                for group in Group.objects.all():
                    try:
                        default_permissions = GROUP_DEFAULT_PERMISSIONS[group.name]
                        for toggled_model in toggled_models:
                            try:
                                perms = default_permissions[toggled_model.model]
                            except:
                                continue

                            for perm in perms:
                                if perm == "ALL":
                                    group_perms = Permission.objects.filter(content_type=toggled_model)
                                else:
                                    group_perms = Permission.objects.filter(content_type=toggled_model, codename=f"{perm}_{toggled_model.model}")
                            group.permissions.add(*group_perms)
                    except:
                        raise Exception("There exists a group that does not have a specified default in the schema. Remove this group or add it to the schema to turn on this setting.")
                    
                return
        # Remove all permissions related to setting when turning off
        else:
            with transaction.atomic():
                for group in Group.objects.all():
                    for toggled_model in toggled_models:
                        perms_to_remove = Permission.objects.filter(content_type=toggled_model)
                        group.permissions.remove(*perms_to_remove)
                return

    
class SettingPermission(models.Model):
    setting = models.ForeignKey(Setting, on_delete=models.CASCADE)
    content_type = models.OneToOneField(ContentType, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.setting}_toggles_{self.content_type}"