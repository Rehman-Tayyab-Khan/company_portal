from django.contrib import admin
from .models import Employee

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'email', 'department', 'salary', 'joining_date']
    list_filter = ['department', 'joining_date']
    search_fields = ['full_name', 'email', 'department']
    ordering = ['-created_at']
