from django import forms
from django.contrib.auth import get_user_model
from .models import Company

User = get_user_model()

class RegistrationForm(forms.ModelForm):
    # Common fields for both roles
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    
    # Choice fields for Employer workflow
    company_action = forms.ChoiceField(
        choices=[('new', 'Register New Company'), ('join', 'Join Existing Company')],
        widget=forms.RadioSelect,
        required=False
    )
    existing_company = forms.ModelChoiceField(
        queryset=Company.objects.filter(status='verified'), # Sirf verified companies select kar sakein
        required=False,
        empty_label="Select Existing Company"
    )

    # Fields for Registering a New Company
    company_name = forms.CharField(max_length=255, required=False)
    company_website = forms.URLField(required=False)
    company_location = forms.CharField(max_length=255, required=False)
    company_industry = forms.CharField(max_length=100, required=False)
    company_reg_number = forms.CharField(max_length=100, required=False)

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'role', 'password']

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        # 1. Password Match Validation
        if password != confirm_password:
            raise forms.ValidationError("Passwords do not match!")

        # 2. Employer specific custom validation
        if role == 'employer':
            company_action = cleaned_data.get('company_action')
            
            if company_action == 'join':
                if not cleaned_data.get('existing_company'):
                    raise forms.ValidationError("Please select the existing company you want to join.")
            
            elif company_action == 'new':
                if not cleaned_data.get('company_name') or not cleaned_data.get('company_location'):
                    raise forms.ValidationError("Company Name and Location are required to register a new company.")
                
                # Check duplicate company name
                if Company.objects.filter(name__iexact=cleaned_data.get('company_name')).exists():
                    raise forms.ValidationError("A company with this name is already registered.")
                    
        return cleaned_data