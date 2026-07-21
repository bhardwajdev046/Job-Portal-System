from django import forms
from django.contrib.auth import get_user_model
from .models import CompanyJoinRequest, Job, Company

User = get_user_model()

class RegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput())
    confirm_password = forms.CharField(widget=forms.PasswordInput())
    
    # HTML ke custom fields ko bina strict validation restriction ke set kiya
    role = forms.CharField(required=True)
    company_action = forms.CharField(required=False)
    
    company_name = forms.CharField(required=False)
    company_location = forms.CharField(required=False)
    company_website = forms.URLField(required=False)
    company_industry = forms.CharField(required=False)
    company_reg_number = forms.CharField(required=False)
    
    existing_company = forms.CharField(required=False)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'first_name', 'last_name']

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        role = cleaned_data.get("role")
        company_action = cleaned_data.get("company_action")

        # 1. Password Match Verification
        if password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match!")

        # 2. Employer details strict check tabhi hoga jab role employer ho
        if role == 'employer':
            if company_action == 'new':
                if not cleaned_data.get('company_name'):
                    self.add_error('company_name', 'Company name is required.')
                if not cleaned_data.get('company_location'):
                    self.add_error('company_location', 'Company location is required.')
            elif company_action == 'join':
                if not cleaned_data.get('existing_company'):
                    self.add_error('existing_company', 'Please select a company to join.')

        return cleaned_data

class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = [
            'title', 'location', 'job_type', 'work_mode',
            'experience_required', 'skills_required', 'openings', 'deadline',
            'salary_min', 'salary_max', 'category', 'description'
        ]
        
        # Django Widgets se HTML input fields ko design aur placeholder dena
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'e.g. Senior Software Engineer'
            }),
            'company_name': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'e.g. Acme Tech Solutions'
            }),
            'location': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'e.g. Remote / Mumbai, India'
            }),
            'job_type': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'e.g. Full-time, Part-time, Contract'
            }),
            'category': forms.Select(attrs={
                'class': 'form-select'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 5, 
                'placeholder': 'Describe the roles, responsibilities, and requirements for this position...'
            }),
            'deadline': forms.DateInput(attrs={'type': 'date'}),
        }

class CompanyJoinRequestForm(forms.ModelForm):
    company = forms.ModelChoiceField(
        # 🔥 Sabhi verified (aur pending) companies show karne ke liye:
        queryset=Company.objects.all(), 
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-3 rounded-xl border border-gray-200 dark:border-slate-700 dark:bg-slate-800 focus:ring-2 focus:ring-blue-500'
        }),
        empty_label="-- Select Registered Company --"
    )

    class Meta:
        model = CompanyJoinRequest
        fields = ['company']