from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User
from django.utils.translation import gettext_lazy as _


# class UserAdmin(BaseUserAdmin):
#     from django.contrib import admin


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('email', 'first_name', 'last_name',
                    'is_teacher', 'is_staff', 'is_active', 'profile_picture')
    list_filter = ('is_teacher', 'is_student', 'is_staff', 'is_active')
    search_fields = ('email', 'first_name', 'last_name', 'id')
    ordering = ('-date_joined',)
    readonly_fields = ('id', 'date_joined')

    # uisng fieldsets to organize the user details in the admin interface
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        (_('Personal Info'), {'fields': ('first_name',
         'last_name', 'profile_picture', 'device_id')}),
        (_('Permissions'), {'fields': ('is_teacher', 'is_student',
         'is_staff', 'is_active', 'groups', 'user_permissions')}),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )
