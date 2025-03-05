from django.contrib import admin

# Register your models here.
from .models import TaskType, Task
# admin.site.register(TaskType)
admin.site.register(TaskType)
admin.site.register(Task)
# admin.site.register(Subtask)
# admin.site.register(Progress)
# admin.site.register(FileRecord)