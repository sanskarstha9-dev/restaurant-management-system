from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class RMSUserAdmin(UserAdmin):
    # Show the role in the list and let the admin filter by it
    list_display = ('username', 'first_name', 'last_name', 'role', 'is_active')
    list_filter = ('role', 'is_active')

    # Add the role field to the edit page and the "add user" page
    fieldsets = UserAdmin.fieldsets + (
        ('Restaurant role', {'fields': ('role',)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Restaurant role', {'fields': ('role',)}),
    )
