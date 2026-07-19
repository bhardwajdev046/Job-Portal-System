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
    print(f"\n📢 REQ METHOD: {request.method} | POST DATA: {request.POST.dict()}\n")
    if request.user.is_authenticated:
        return redirect('home')
        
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
        
    return render(request, 'accounts/register.html', {'form': form})

# ==================== 2. POST JOB VIEW (Strict Rules) ====================
# ==================== 2. POST JOB VIEW (Strict Rules) ====================
# @login_required
# def post_job(request):
#     # Live fresh user state database se fetch karne ke liye (.refresh_from_db() ya manual model check)
#     # Taki session cache wali problem kabhi aaye hi na!
#     user = request.user
    
#     # Rule 1: Role check
#     if user.role != 'employer':
#         messages.error(request, "Only employers can post jobs.")
#         return redirect('home')
        
#     # Rule 2 & 3: Database se bilkul live current values check karna
#     if not user.company or user.company.status != 'verified':
#         messages.error(request, "Your company is not verified yet by Portal Admin.")
#         return redirect('home')

#     if not user.is_approved:
#         messages.error(request, "Your account is pending approval from your Company Admin.")
#         return redirect('home')

#     if request.method == 'POST':
#         form = JobForm(request.POST)
#         if form.is_valid():
#             job = form.save(commit=False)
#             job.user = user
#             job.company_name = user.company.name 
#             job.save()
#             messages.success(request, "Job posted successfully!")
#             return redirect('home')
#     else:
#         form = JobForm()
        
#     return render(request, 'jobs/post_job.html', {'form': form})

# ==================== 2. POST JOB VIEW (Strict Rules with Debugger) ====================
# jobs/views.py ke andar aapka updated function:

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