from django.contrib import admin

from user_auth.models import CustomUser

admin.site.register(CustomUser)
