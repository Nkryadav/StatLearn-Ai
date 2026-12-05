from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, UserProfile, Department


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'created_at')
    search_fields = ('name', 'code')


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'department', 'is_active')
    list_filter = ('role', 'department', 'is_active')
    fieldsets = BaseUserAdmin.fieldsets + (
        ('StatLearn Info', {'fields': ('role', 'department', 'designation', 'employee_id', 'phone')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('StatLearn Info', {'fields': ('role', 'department', 'designation', 'employee_id', 'phone')}),
    )
    search_fields = ('username', 'email', 'first_name', 'last_name', 'employee_id')


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'total_learning_hours', 'overall_competency_score')
    search_fields = ('user__username',)
