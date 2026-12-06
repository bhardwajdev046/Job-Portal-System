from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.contrib import messages
import os
import zipfile
from io import BytesIO
from django.http import HttpResponse

import jobs

import jobs

# Aapke forms aur models import
from .forms import JobForm, RegistrationForm
from .models import Job, Application, Category, Company, CompanyJoinRequest, User

# ==================== 1. REGISTER VIEW (Naya Dynamic System) ====================
def register(request):
    print(f"\n📢 REQ METHOD: {request.method} | POST DATA: {request.POST.dict()}\n")
    if request.user.is_authenticated:
        return redirect('home')
        
    companies = Company.objects.all()
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            
            # HTML request body se direct value capture kar rahe hain safety ke liye
            user.first_name = request.POST.get('first_name', '')
            user.last_name = request.POST.get('last_name', '')
            
            role = request.POST.get('role', 'candidate')
            user.role = role

            if role == 'candidate':
                user.is_approved = True
                user.save()
                messages.success(request, "Candidate account created successfully! Please login.")
                return redirect('login')
                
            elif role == 'employer':
                company_action = request.POST.get('company_action')
                
                if company_action == 'new':
                    new_company = Company.objects.create(
                        name=request.POST.get('company_name'),
                        website=request.POST.get('company_website', ''),
                        location=request.POST.get('company_location'),
                        industry=request.POST.get('company_industry', ''),
                        registration_number=request.POST.get('company_reg_number', ''),
                        status='pending'
                    )
                    user.company = new_company
                    user.employer_role = 'admin'
                    user.is_approved = True      
                    user.save()
                    messages.success(request, "Company registered! Waiting for Admin verification.")
                    return redirect('login')
                    
                elif company_action == 'join':
                    company_id = request.POST.get('existing_company')
                    if company_id:
                        selected_company = Company.objects.get(id=company_id)
                        user.company = selected_company
                    
                    user.employer_role = 'recruiter'
                    user.is_approved = False 
                    user.save()
                    
                    CompanyJoinRequest.objects.create(user=user, company=user.company)
                    messages.success(request, "Account created! Join request sent to Company Admin.")
                    return redirect('login')
        else:
            # Agar form invalid hua toh ye chalega
            print(f"\n❌ FORM ERRORS DIRECTLY: {form.errors.as_text()}\n")
            messages.error(request, f"Validation Failed: {form.errors}")
    else:
        form = RegistrationForm()
        
    return render(request, 'accounts/register.html', {
        'form': form,
        'companies': companies
    })

# ==================== 2. POST JOB VIEW (Strict Rules) ====================

@login_required
def post_job(request):
    # Live fresh data check karne ke liye user record refresh kar rahe hain
    request.user.refresh_from_db()
    user = request.user

    # --- TERMINAL PAR DETAILS PRINT KARNE KE LIYE (UNTOUCHED) ---
    print("\n🕵️‍♂️ ====== DEBUGGING POST JOB EXTRACTION ======")
    print(f"👤 USERNAME: {user.username}")
    print(f"🎭 USER ROLE: {user.role}")
    print(f"✅ IS APPROVED (USER): {user.is_approved}")
    print(f"🏢 HAS COMPANY linked?: {user.company is not None}")
    if user.company:
        print(f"📊 COMPANY NAME: {user.company.name}")
        print(f"🛡️ COMPANY STATUS IN DB: '{user.company.status}'")
    print("=============================================\n")

    # Rule 1: Role check
    if user.role != 'employer':
        messages.error(request, "Only employers can post jobs.")
        return redirect('home')
        
    # Rule 2: Company verification check
    if not user.company or user.company.status != 'verified':
        messages.error(request, "Your company is not verified yet by Portal Admin.")
        return redirect('home')

    # Rule 3: Individual recruiter approval check
    if not user.is_approved:
        messages.error(request, "Your account is pending approval from your Company Admin.")
        return redirect('home')

    # --- FORM SUBMISSION HANDLING ---
    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            # 1. Form data ko temporary hold par lein (Database mein abhi save nahi hoga)
            job = form.save(commit=False)
            
            # 2. Logged-in User ko job author ki tarah map karein
            job.user = user
            
            # 3. AUTOMATION: Logged-in employer ki verified company ka naam automatically set karein
            job.company_name = user.company.name 
            
            # 4. Final entry database mein save karein
            job.save()
            
            messages.success(request, "Job posted successfully!")
            return redirect('home')
    else:
        # GET request par empty form render karein (forms.py se company_name already removed hai)
        form = JobForm()
        
    return render(request, 'jobs/post_job.html', {'form': form})

# ==================== 3. HOME VIEW ====================
from django.db.models import Count, Q

def home(request):
    # Search & Filter Parameters
    query = request.GET.get('search', '')
    cat_id = request.GET.get('category', '')
    location = request.GET.get('location', '')
    job_type = request.GET.get('job_type', '')
    work_mode = request.GET.get('work_mode', '')
    experience = request.GET.get('experience', '')

    # Base Queryset
    jobs = Job.objects.all().order_by('-created_at')

    # Apply Filters
    if query:
        jobs = jobs.filter(Q(title__icontains=query) | Q(company_name__icontains=query))
    if cat_id:
        jobs = jobs.filter(category__id=cat_id)
    if location:
        jobs = jobs.filter(location__icontains=location)
    if job_type:
        jobs = jobs.filter(job_type__iexact=job_type)
    if work_mode and hasattr(Job, 'work_mode'):
        jobs = jobs.filter(work_mode__iexact=work_mode)

    # Categories and Companies Data
    categories = Category.objects.annotate(total_jobs=Count('job')).order_by('-total_jobs')[:12]

    # 🔥 Modal ke liye SAARI categories (bina kisi limit ke):
    all_categories = Category.objects.annotate(total_jobs=Count('job')).order_by('name')
    verified_companies = Company.objects.filter(status='verified')[:10]

    # Live Counters Stats
    stats = {
        'total_jobs': Job.objects.count(),
        'total_companies': Company.objects.filter(status='verified').count(),
        'total_users': User.objects.filter(role='candidate').count(),
    }

    context = {
        'jobs': jobs,
        'categories': categories,
        'all_categories': all_categories,
        'verified_companies': verified_companies,
        'stats': stats,
        'selected_category': cat_id,
        'selected_job_type': job_type,
        'selected_work_mode': work_mode,
        'selected_location': location,
        'query': query,
    }
    return render(request, 'home.html', context)


# ==================== 4. JOB DETAIL VIEW ====================

from .models import Job
from .utils import get_ai_match_score


def job_detail(request, pk):
    job = get_object_or_404(Job, id=pk)
    ai_analysis = None

    if request.user.is_authenticated:
        # 1️⃣ CANDIDATE SKILLS FETCHING LOGIC
        user_skills = ""

        # Check karein agar request.user ke paas profile relation hai
        if hasattr(request.user, "profile") and request.user.profile:
            user_skills = getattr(request.user.profile, "skills", "") or ""
        elif hasattr(request.user, "skills"):
            user_skills = getattr(request.user, "skills", "") or ""

        user_skills = str(user_skills).strip()

        # 2️⃣ JOB REQUIRED SKILLS FETCHING LOGIC (Universal Handling)
        req_skills = ""

        # Check different possible field names in Job model
        skills_field = (
            getattr(job, "skills", None)
            or getattr(job, "required_skills", None)
            or getattr(job, "skills_required", None)
        )

        if skills_field is not None:
            if hasattr(skills_field, "all"):  # ManyToMany or Taggit Manager
                try:
                    req_skills = ", ".join(
                        [str(s.name) for s in skills_field.all()]
                    )
                except AttributeError:
                    req_skills = ", ".join([str(s) for s in skills_field.all()])
            else:  # CharField or Text
                req_skills = str(skills_field)

        # Fallback: Agar required skills field direct object se pass na mile toh Description hi heavy fallback maana jayega
        if not req_skills:
            req_skills = job.description

        # 3️⃣ TERMINAL DEBUG PRINTING (Problem identify karne ke liye)
        print("\n=================== 🤖 AI DEBUG LOGS ===================")
        print("1. Job Title        :", job.title)
        print("2. Job Description  :", job.description)
        print("3. Job Req Skills   :", req_skills)
        print("4. Candidate User   :", request.user.username)
        print("5. Candidate Skills :", user_skills)
        print("========================================================\n")

        # 4️⃣ CALL AI UTILITY
        ai_analysis = get_ai_match_score(
            job_description=job.description,
            required_skills=req_skills,
            candidate_skills=user_skills,
        )

    context = {
        'job': job,
        'ai_analysis': ai_analysis,
    }
    return render(request, 'jobs/job_detail.html', context)
    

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
    if request.user.role != 'employer':
        return redirect('home')
        
    my_jobs = Job.objects.filter(user=request.user).prefetch_related('applications')
    
    # 📊 Analytics Calculations
    total_posted_jobs = my_jobs.count()
    total_applications = Application.objects.filter(job__user=request.user).count()
    shortlisted_candidates = Application.objects.filter(job__user=request.user, status='Accepted').count()
    
    context = {
        'jobs': my_jobs,
        'total_posted_jobs': total_posted_jobs,
        'total_applications': total_applications,
        'shortlisted_candidates': shortlisted_candidates,
    }
    return render(request, 'jobs/dashboard.html', context)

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


from django.http import JsonResponse
from django.contrib.admin.views.decorators import staff_member_required
from .models import Company

# 1. Admin Dashboard View (Jahan saari pending companies dikhengi)
@staff_member_required  # Sirf admin/staff hi is page ko khol payenge
def portal_admin_dashboard(request):
    pending_companies = Company.objects.filter(status='pending')
    return render(request, 'jobs/portal_admin_dashboard.html', {'pending_companies': pending_companies})

# 2. Real-Time Status Change API Endpoint
# jobs/views.py ke andar update_company_status function ko isse replace karein:
@staff_member_required
def update_company_status(request, company_id):
    if request.method == 'POST':
        action = request.POST.get('action')
        company = get_object_or_404(Company, id=company_id)
        
        if action == 'approve':
            company.status = 'verified'
            company.save()
            
            # 🔥 SAFE BET: Company ke status ke sath-sath portal par jitne bhi users
            # is company se linked hain un sabhi ko approve kar do!
            from django.contrib.auth import get_user_model
            User = get_user_model()
            User.objects.filter(company=company).update(is_approved=True)
            
            return JsonResponse({'status': 'success', 'message': f'Company {company.name} Verified Successfully!'})
            
        elif action == 'reject':
            company.status = 'rejected'
            company.save()
            return JsonResponse({'status': 'success', 'message': f'Company {company.name} Rejected.'})
            
    return JsonResponse({'status': 'error', 'message': 'Invalid Request'}, status=400)


from django.contrib.auth import get_user_model

User = get_user_model()
def company_detail(request, company_id):
    # 1. Company profile fetch kar rahe hain
    company = get_object_or_404(Company, pk=company_id)
    
    # 2. Is company ki saari jobs fetch kar rahe hain
    company_jobs = Job.objects.filter(company_name=company.name).order_by('-id')
    total_jobs_count = company_jobs.count()
    
    # 3. Total verified/approved employees (recruiters) is company ke
    # Kyunki user model mein company ForeignKey/OneToOne hota hai
    try:
        total_employees_count = User.objects.filter(company=company).count()
    except Exception:
        total_employees_count = 1
    context = {
        'company': company,
        'company_jobs': company_jobs,
        'total_jobs_count': total_jobs_count,
        'total_employees_count': total_employees_count if total_employees_count > 0 else 1, # Default 1 min recruiter
    }
    
    return render(request, 'jobs/company_detail.html', context)

# 📦 Download All Resumes as ZIP File View
@login_required
def download_all_resumes(request, job_id):
    job = get_object_or_404(Job, id=job_id, user=request.user)
    applications = job.applications.filter(resume__isnull=False).exclude(resume='')

    if not applications.exists():
        messages.error(request, "No resumes found to download.")
        return redirect('employer_dashboard')

    # InMemory ZIP File Creation
    zip_buffer = BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        for app in applications:
            if app.resume and os.path.exists(app.resume.path):
                # File ka unique naam (e.g. CandidateName_Resume.pdf)
                file_name = f"{app.user.username}_{os.path.basename(app.resume.name)}"
                zip_file.write(app.resume.path, file_name)

    zip_buffer.seek(0)
    response = HttpResponse(zip_buffer, content_type='application/zip')
    response['Content-Disposition'] = f'attachment; filename="{job.title}_All_Resumes.zip"'
    return response