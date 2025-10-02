from django.contrib import admin

from .models import CustomUser


class CustomUserAdmin(admin.ModelAdmin):
    fields = ("email", "first_name", "last_name", "groups")
    list_display = ("email", "first_name", "last_name", "is_staff")
    ordering = ("email",)


admin.site.register(CustomUser, CustomUserAdmin)
