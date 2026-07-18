from django.db import models
from django.contrib.auth.models import AbstractUser

# 1. Custom User Model (Roles handle karne ke liye)
class User(AbstractUser):
    IS_CANDIDATE = 'candidate'
    IS_EMPLOYER = 'employer'
    
    ROLE_CHOICES = [
        (IS_CANDIDATE, 'Candidate (Job Seeker)'),
        (IS_EMPLOYER, 'Employer / Company'),
    ]
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=IS_CANDIDATE)
    
    # Employer specific roles within a company
    IS_COMPANY_ADMIN = 'admin'
    IS_RECRUITER = 'recruiter'
    
    EMP_ROLE_CHOICES = [
        (IS_COMPANY_ADMIN, 'Company Admin'),
        (IS_RECRUITER, 'Recruiter'),
    ]
    
    employer_role = models.CharField(max_length=20, choices=EMP_ROLE_CHOICES, null=True, blank=True)
    is_approved = models.BooleanField(default=False) # Recruiter approval by Company Admin
    
    # Linking User to Company
    company = models.ForeignKey('Company', on_delete=models.SET_NULL, null=True, blank=True, related_name='employees')


# 2. Company Model (Verification Status aur Industry ke sath)
class Company(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_VERIFIED = 'verified'
    STATUS_REJECTED = 'rejected'
    
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending Verification'),
        (STATUS_VERIFIED, 'Verified'),
        (STATUS_REJECTED, 'Rejected'),
    ]

    name = models.CharField(max_length=255, unique=True)
    website = models.URLField(max_length=200, blank=True, null=True)
    location = models.CharField(max_length=255)
    industry = models.CharField(max_length=100, blank=True, null=True) # Future filters ke liye
    registration_number = models.CharField(max_length=100, blank=True, null=True) # GST/CIN
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.get_status_display()})"


# 3. Join Request Model (Jab koi dusra HR request bhejega)
class CompanyJoinRequest(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='join_requests')
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='requests')
    is_actioned = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} -> {self.company.name}"