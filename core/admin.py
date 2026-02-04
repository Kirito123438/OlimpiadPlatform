from django.contrib import admin
from .models import Task, Profile # Удали Match отсюда

admin.site.register(Task)
admin.site.register(Profile)
# admin.site.register(Match) # Закомментируй или удали эту строку