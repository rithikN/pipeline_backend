from django.contrib import admin

# Register your models here.
# from django.contrib.auth.models import User
from .models import Department, UserType, Employee, Artist, Tech, Production, HR


# admin.site.register(User)
admin.site.register(Department)
admin.site.register(UserType)
admin.site.register(Employee)
admin.site.register(Artist)
admin.site.register(Tech)
admin.site.register(Production)
admin.site.register(HR)