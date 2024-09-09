from django.contrib import admin
from .models import Badge, Student, HasBadge, Task, TaskStatus, DoneTask, EventType, HasAttended

# Register your models here.
admin.site.register(Badge)
admin.site.register(Student)
admin.site.register(HasBadge)
admin.site.register(Task)
admin.site.register(TaskStatus)
admin.site.register(DoneTask)
admin.site.register(EventType)
admin.site.register(HasAttended)