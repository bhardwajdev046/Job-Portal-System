from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, CandidateUser, EmployerUser, Category, Company, Job, Application # 👈 Category, Company, Job ko import kiya

# Base config jo dono panels use karenge
class CustomUserAdmin(UserAdmin):
    model = User
    fieldsets = UserAdmin.fieldsets + (
        ('Custom Fields', {'fields': ('role', 'employer_role', 'is_approved', 'company')}),
    )
    list_display = ['username', 'email', 'role', 'is_approved', 'is_staff']

# 1. Candidate Admin Configuration
@admin.register(CandidateUser)
class CandidateUserAdmin(CustomUserAdmin):
    def get_queryset(self, request):
        return super().get_queryset(request).filter(role='candidate')

# 2. Employer Admin Configuration
@admin.register(EmployerUser)
class EmployerUserAdmin(CustomUserAdmin):
    list_display = ['username', 'email', 'company', 'employer_role', 'is_approved']
    
    def get_queryset(self, request):
        return super().get_queryset(request).filter(role='employer')

# ==================== GAYAB HUYE OPTIONS WAPAS LANE KE LIYE ====================

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'name']  # Category dashboard standard model list dikhane ke liye

@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ['name', 'registration_number', 'location', 'status']
    list_filter = ['status']

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ['title', 'company_name', 'job_type', 'created_at']

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'job', 'status', 'created_at']
    list_filter = ['status', 'created_at']