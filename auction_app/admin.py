from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import UserModel
import os

class UserModelAdmin(UserAdmin):

    model = UserModel
    list_display = ('username', 'phone', 'email', 'firstname', 'lastname',
                    'user_credit', 'is_staff', 'is_active')
    
    list_filter = ('is_staff', 'is_active')

    search_fields = ('username', 'email')

    ordering = ('username',)

    fieldsets = (
        (None, {'fields': ('username', 'email', 'password')}),
        ('Personal Info', {'fields': ('firstname', 'lastname', 'phone')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser',
                                    'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login',)}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2',
                       'is_staff', 'is_active')}),
    )
    exclude = ('date_joined',)
admin.site.register(UserModel, UserModelAdmin)