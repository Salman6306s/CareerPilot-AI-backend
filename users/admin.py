from django.contrib import admin
from .models import User, Career, Skill, Application

admin.site.register(User)
admin.site.register(Career)
admin.site.register(Skill)
admin.site.register(Application)
