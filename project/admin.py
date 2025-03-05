from django.contrib import admin

# Register your models here.
from .models import Project, ProjectConfig, Episode, Sequence, Shot, ReferenceFile

admin.site.register(Project)
admin.site.register(ProjectConfig)
admin.site.register(Episode)
admin.site.register(Sequence)
admin.site.register(Shot)
admin.site.register(ReferenceFile)
