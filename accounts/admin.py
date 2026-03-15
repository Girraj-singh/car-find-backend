from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, MobileNumber, OTPToken


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display  = ['email', 'full_name', 'block_name', 'flat_number', 'role', 'is_active', 'date_joined']
    list_filter   = ['role', 'is_active']
    search_fields = ['email', 'full_name', 'block_name']
    ordering      = ['-date_joined']
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal', {'fields': ('full_name', 'block_name', 'flat_number')}),
        ('Permissions', {'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Dates', {'fields': ('date_joined', 'last_login')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'full_name', 'block_name', 'flat_number', 'password1', 'password2', 'role'),
        }),
    )

@admin.register(MobileNumber)
class MobileAdmin(admin.ModelAdmin):
    list_display  = ['user', 'number', 'is_primary']
    list_filter   = ['is_primary']
    search_fields = ['number', 'user__full_name']

@admin.register(OTPToken)
class OTPAdmin(admin.ModelAdmin):
    list_display = ['email', 'otp_code', 'created_at', 'expires_at', 'is_used']
    list_filter  = ['is_used']
