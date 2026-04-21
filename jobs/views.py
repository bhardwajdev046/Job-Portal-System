from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import JobForm
from .models import Job, Application
from django.views.decorators.http import require_POST
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string # Ye zaroori hai
from django.utils.html import strip_tags


@login_required
def post_job(request):
    # Check karein ki user Employer hai ya nahi
    if not request.user.is_employer:
        return redirect('home') # Sirf recruiters allow hain
        
    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.user = request.user
            job.save()
            return redirect('home')
    else:
        form = JobForm()
    return render(request, 'jobs/post_job.html', {'form': form})

# Home page par saari jobs dikhane ke liye update karein
def home(request):
    query = request.GET.get('search')
    if query:
        # Title ya Company name mein search karega
        jobs = Job.objects.filter(title__icontains=query) | Job.objects.filter(company_name__icontains=query)
    else:
        jobs = Job.objects.all().order_by('-created_at')
    
    return render(request, 'home.html', {'jobs': jobs})

def job_detail(request, pk):
    job = get_object_or_404(Job, pk=pk)
    # Check karein ki kya user ne pehle hi apply kar diya hai
    has_applied = False
    if request.user.is_authenticated:
        has_applied = Application.objects.filter(job=job, user=request.user).exists()
    
    return render(request, 'jobs/job_detail.html', {
        'job': job,
        'has_applied': has_applied
    })
    
@login_required
def apply_job(request, pk):
    job = get_object_or_404(Job, pk=pk)
    
    # Check karein user Employer toh nahi hai?
    if request.user.is_employer:
        return redirect('home')

    if request.method == 'POST':
        resume = request.FILES.get('resume')
        cover_letter = request.POST.get('cover_letter')
        
        # Application create karein
        Application.objects.create(
            job=job,
            user=request.user,
            resume=resume,
            cover_letter=cover_letter
        )
        return redirect('job_detail', pk=pk)
        
    return render(request, 'jobs/apply_form.html', {'job': job})

@login_required
def employer_dashboard(request):
    # Check: Sirf Employer hi ye page dekh sake
    if not request.user.is_employer:
        return redirect('home')
        
    # Is employer ki saari jobs aur unke applications mangwana
    my_jobs = Job.objects.filter(user=request.user).prefetch_related('applications')
    
    return render(request, 'jobs/dashboard.html', {'jobs': my_jobs})

@login_required
def candidate_dashboard(request):
    if request.user.is_employer:
        return redirect('employer_dashboard')
        
    # User ne jahan apply kiya hai wo saari applications mangwao
    my_applications = Application.objects.filter(user=request.user).select_related('job')
    
    return render(request, 'jobs/candidate_dashboard.html', {'applications': my_applications})

@login_required
@require_POST
def update_application_status(request, app_id):
    application = get_object_or_404(Application, id=app_id, job__user=request.user)
    new_status = request.POST.get('status')
    
    if new_status in ['Accepted', 'Rejected', 'Pending']:
        application.status = new_status
        application.save()
        
        # subject = f"Update on your application for {application.job.title}"
        
        # if new_status == 'Accepted':
        #     message = f"Hi {application.user.username},\n\nCongratulations! Your application for '{application.job.title}' at {application.job.company_name} has been Accepted. The recruiter will contact you soon."
        # elif new_status == 'Rejected':
        #     message = f"Hi {application.user.username},\n\nThank you for your interest in the '{application.job.title}' position. Unfortunately, the company has decided to move forward with other candidates at this time."
        # else:
        #     message = f"Hi {application.user.username},\n\nYour application status for '{application.job.title}' has been moved to Pending."

        # # Actual Send Command
        # try:
        #     send_mail(
        #         subject,
        #         message,
        #         settings.EMAIL_HOST_USER,
        #         [application.user.email], # Candidate ki email ID
        #         fail_silently=False,
        #     )
        #     print("Email sent successfully to console!")
        context = {
            'username': application.user.username,
            'job_title': application.job.title,
            'status': new_status,
        }
        html_message = render_to_string('emails/status_email.html', context)
        plain_message = strip_tags(html_message) # Plain text version for safety

        try:
            send_mail(
                subject=f"Update: {application.job.title} Application",
                message=plain_message,
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[application.user.email],
                html_message=html_message, # Ye HTML version bhejega
                fail_silently=False,
            )
        except Exception as e:
            print(f"Email error: {e}")
    
    return redirect('employer_dashboard')


# @login_required
# @require_POST
# def update_application_status(request, app_id):
#     application = get_object_or_404(Application, id=app_id, job__user=request.user)
#     new_status = request.POST.get('status')
    
#     if new_status in ['Accepted', 'Rejected', 'Pending']:
#         application.status = new_status
#         application.save()

#         # HTML Content Taiyaar karna
#         context = {
#             'username': application.user.username,
#             'job_title': application.job.title,
#             'status': new_status,
#         }
#         html_message = render_to_string('emails/status_email.html', context)
#         plain_message = strip_tags(html_message) # Plain text version for safety

#         try:
#             send_mail(
#                 subject=f"Update: {application.job.title} Application",
#                 message=plain_message,
#                 from_email=settings.EMAIL_HOST_USER,
#                 recipient_list=[application.user.email],
#                 html_message=html_message, # Ye HTML version bhejega
#                 fail_silently=False,
#             )
#         except Exception as e:
#             print(f"Email error: {e}")
    
#     return redirect('employer_dashboard')