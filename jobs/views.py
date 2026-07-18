from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.contrib import messages

# Aapke forms aur models import
from .forms import JobForm, RegistrationForm
from .models import Job, Application, Category, Company, CompanyJoinRequest

# ==================== 1. REGISTER VIEW (Naya Dynamic System) ====================
def register(request):
    if request.user.is_authenticated:
        return redirect('home')
        
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            
            role = form.cleaned_data.get('role')
            
            if role == 'candidate':
                user.role = 'candidate'
                user.is_approved = True # Candidate ko approval ki zaroorat nahi hai
                user.save()
                messages.success(request, "Candidate account created successfully! Please login.")
                return redirect('login')
                
            elif role == 'employer':
                user.role = 'employer'
                company_action = form.cleaned_data.get('company_action')
                
                if company_action == 'new':
                    # Nayi company ban rahi hai -> Auto Admin aur Verified Company Admin banega
                    new_company = Company.objects.create(
                        name=form.cleaned_data.get('company_name'),
                        website=form.cleaned_data.get('company_website'),
                        location=form.cleaned_data.get('company_location'),
                        industry=form.cleaned_data.get('company_industry'),
                        registration_number=form.cleaned_data.get('company_reg_number'),
                        status='pending' # Main Admin verifies this later
                    )
                    user.company = new_company
                    user.employer_role = 'admin'
                    user.is_approved = True      
                    user.save()
                    messages.success(request, "Company registered & Admin account created! Waiting for Portal Admin verification.")
                    return redirect('login')
                    
                elif company_action == 'join':
                    # Existing Company Join kar raha hai -> Role = Recruiter, Pending Approval
                    selected_company = form.cleaned_data.get('existing_company')
                    user.company = selected_company
                    user.employer_role = 'recruiter'
                    user.is_approved = False 
                    user.save()
                    
                    # Join request log karein
                    CompanyJoinRequest.objects.create(user=user, company=selected_company)
                    
                    messages.success(request, "Account created successfully! A join request has been sent to the Company Admin.")
                    return redirect('login')
        else:
            messages.error(request, "Please fix the errors below.")
    else:
        form = RegistrationForm()
        
    return render(request, 'jobs/register.html', {'form': form})


# ==================== 2. POST JOB VIEW (Strict Rules) ====================
@login_required
def post_job(request):
    # Rule 1: Role check
    if request.user.role != 'employer':
        messages.error(request, "Only employers can post jobs.")
        return redirect('home')
        
    # Rule 2: Company verification check
    if not request.user.company or request.user.company.status != 'verified':
        messages.error(request, "Your company is not verified yet by Portal Admin.")
        return redirect('home')

    # Rule 3: Individual recruiter approval check
    if not request.user.is_approved:
        messages.error(request, "Your account is pending approval from your Company Admin.")
        return redirect('home')

    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.user = request.user
            job.company_name = request.user.company.name 
            job.save()
            messages.success(request, "Job posted successfully!")
            return redirect('home')
    else:
        form = JobForm()
        
    return render(request, 'jobs/post_job.html', {'form': form})


# ==================== 3. HOME VIEW ====================
def home(request):
    categories = Category.objects.all()
    cat_id = request.GET.get('category')
    query = request.GET.get('search')
    
    jobs = Job.objects.all().order_by('-created_at')

    if cat_id:
        jobs = jobs.filter(category__id=cat_id)

    if query:
        jobs = jobs.filter(title__icontains=query) | jobs.filter(company_name__icontains=query)

    return render(request, 'home.html', {
        'jobs': jobs, 
        'categories': categories,
        'selected_category': cat_id 
    })


# ==================== 4. JOB DETAIL VIEW ====================
def job_detail(request, pk):
    job = get_object_or_404(Job, pk=pk)
    has_applied = False
    if request.user.is_authenticated:
        has_applied = Application.objects.filter(job=job, user=request.user).exists()
    
    return render(request, 'jobs/job_detail.html', {
        'job': job,
        'has_applied': has_applied
    })
    

# ==================== 5. APPLY JOB VIEW ====================
@login_required
def apply_job(request, pk):
    job = get_object_or_404(Job, pk=pk)
    
    # Updated Check: Role-based redirect
    if request.user.role == 'employer':
        messages.error(request, "Employers cannot apply for jobs.")
        return redirect('home')

    if request.method == 'POST':
        resume = request.FILES.get('resume')
        cover_letter = request.POST.get('cover_letter')
        
        Application.objects.create(
            job=job,
            user=request.user,
            resume=resume,
            cover_letter=cover_letter
        )
        messages.success(request, "Applied successfully!")
        return redirect('job_detail', pk=pk)
        
    return render(request, 'jobs/apply_form.html', {'job': job})


# ==================== 6. EMPLOYER DASHBOARD ====================
@login_required
def employer_dashboard(request):
    # Updated Check: Role-based redirect
    if request.user.role != 'employer':
        return redirect('home')
        
    my_jobs = Job.objects.filter(user=request.user).prefetch_related('applications')
    
    return render(request, 'jobs/dashboard.html', {'jobs': my_jobs})


# ==================== 7. CANDIDATE DASHBOARD ====================
@login_required
def candidate_dashboard(request):
    # Updated Check: Role-based redirect
    if request.user.role == 'employer':
        return redirect('employer_dashboard')
        
    my_applications = Application.objects.filter(user=request.user).select_related('job')
    
    return render(request, 'jobs/candidate_dashboard.html', {'applications': my_applications})


# ==================== 8. UPDATE APPLICATION STATUS ====================
@login_required
@require_POST
def update_application_status(request, app_id):
    application = get_object_or_404(Application, id=app_id, job__user=request.user)
    new_status = request.POST.get('status')
    
    if new_status in ['Accepted', 'Rejected', 'Pending']:
        application.status = new_status
        application.save()
        
        context = {
            'username': application.user.username,
            'job_title': application.job.title,
            'status': new_status,
        }
        html_message = render_to_string('emails/status_email.html', context)
        plain_message = strip_tags(html_message)

        try:
            send_mail(
                subject=f"Update: {application.job.title} Application",
                message=plain_message,
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[application.user.email],
                html_message=html_message,
                fail_silently=False,
            )
        except Exception as e:
            print(f"Email error: {e}")
    
    return redirect('employer_dashboard')