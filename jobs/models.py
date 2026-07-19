from django.db import models
from django.contrib.auth.models import AbstractUser

# ==================== 1. USER MODEL ====================
class User(AbstractUser):
    IS_CANDIDATE = 'candidate'
    IS_EMPLOYER = 'employer'
    
    ROLE_CHOICES = [
        (IS_CANDIDATE, 'Candidate (Job Seeker)'),
        (IS_EMPLOYER, 'Employer / Company'),
    ]
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=IS_CANDIDATE)
    
    # Employer specific details
    IS_COMPANY_ADMIN = 'admin'
    IS_RECRUITER = 'recruiter'
    
    EMP_ROLE_CHOICES = [
        (IS_COMPANY_ADMIN, 'Company Admin'),
        (IS_RECRUITER, 'Recruiter'),
    ]
    
    employer_role = models.CharField(max_length=20, choices=EMP_ROLE_CHOICES, null=True, blank=True)
    is_approved = models.BooleanField(default=False)
    
    # Link to Company
    company = models.ForeignKey('Company', on_delete=models.SET_NULL, null=True, blank=True, related_name='employees')
    # jobs/models.py ke class User(AbstractUser) ke andar add karein:
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='jobs_user_groups',
        blank=True
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='jobs_user_permissions',
        blank=True
    )

# ==================== 2. COMPANY MODEL ====================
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
    industry = models.CharField(max_length=100, blank=True, null=True)
    registration_number = models.CharField(max_length=100, blank=True, null=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.get_status_display()})"


# ==================== 3. COMPANY JOIN REQUEST ====================
class CompanyJoinRequest(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='join_requests')
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='requests')
    is_actioned = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} -> {self.company.name}"


# ==================== 4. CATEGORY MODEL ====================
class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


# ==================== 5. JOB MODEL ====================
class Job(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    company_name = models.CharField(max_length=255)
    location = models.CharField(max_length=255)
    job_type = models.CharField(max_length=50)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    experience_required = models.CharField(max_length=50, blank=True, null=True)
    skills_required = models.CharField(max_length=255, blank=True, null=True)
    openings = models.IntegerField(default=1)
    deadline = models.DateField(blank=True, null=True)
    WORK_MODE_CHOICES = [
        ('remote', 'Remote'),
        ('hybrid', 'Hybrid'),
        ('onsite', 'On-site'),
    ]
    work_mode = models.CharField(max_length=20, choices=WORK_MODE_CHOICES, default='onsite') 
    salary_min = models.IntegerField(blank=True, null=True, help_text="Minimum annual salary")
    salary_max = models.IntegerField(blank=True, null=True, help_text="Maximum annual salary")
 

    def __str__(self):
        return self.title


# ==================== 6. APPLICATION MODEL ====================
class Application(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    resume = models.FileField(upload_to='resumes/')
    cover_letter = models.TextField()
    status = models.CharField(max_length=20, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.job.title}"
    
# ==================== PROXY MODELS FOR ADMIN SEPARATION ====================
class CandidateUser(User):
    class Meta:
        proxy = True
        verbose_name = "Candidate (Job Seeker)"
        verbose_name_plural = "Candidates (Job Seekers)"

class EmployerUser(User):
    class Meta:
        proxy = True
        verbose_name = "Employer / Recruiter"
        verbose_name_plural = "Employers / Recruiters"