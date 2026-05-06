from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, EmailPIN


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('email', 'name', 'is_active', 'is_staff', 'date_joined')
    list_filter = ('is_active', 'is_staff')
    search_fields = ('email', 'name')
    ordering = ('-date_joined',)
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Bilgiler', {'fields': ('name',)}),
        ('İzinler', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
    )
    add_fieldsets = (
        (None, {'classes': ('wide',), 'fields': ('email',)}),
    )
    filter_horizontal = ('groups', 'user_permissions')


@admin.register(EmailPIN)
class EmailPINAdmin(admin.ModelAdmin):
    list_display = ('email', 'pin', 'created_at', 'is_used')
    list_filter = ('is_used',)
    search_fields = ('email',)
    ordering = ('-created_at',)
