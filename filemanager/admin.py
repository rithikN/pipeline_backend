# Register your models here.
from django.contrib import admin
from .models import FileTemplate, FileRecord


admin.site.register(FileTemplate)
admin.site.register(FileRecord)

# @admin.register(FileTemplate)
# class FileTemplateAdmin(admin.ModelAdmin):
#     list_display = ('project', 'task_type', 'description', 'created_at')
#     search_fields = ('project__name', 'task_type__name')
#     list_filter = ('project', 'task_type')


# @admin.register(FileRecord)
# class FileRecordAdmin(admin.ModelAdmin):
#     list_display = ('task', 'folder_key', 'file_path', 'version', 'status', 'is_locked', 'is_checked_out')
#     search_fields = ('task__name', 'file_path')
#     list_filter = ('status', 'is_locked', 'is_checked_out')