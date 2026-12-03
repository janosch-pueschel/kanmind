from atexit import register

from django.contrib import admin

from user_auth.models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ["id", "fullname", "username"]