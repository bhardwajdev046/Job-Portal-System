from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import Application

@receiver(post_save, sender=Application)
def send_application_status_email(sender, instance, created, **kwargs):
    # Case 1: Jaise hi Nayi Application submit ho
    if created:
        subject = f"Application Received: {instance.job.title}"
        message = f"Hi {instance.user.first_name or instance.user.username},\n\nYour application for {instance.job.title} at {instance.job.company_name} has been received successfully!\n\nYou can track status on your candidate dashboard."
        
        try:
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else settings.EMAIL_HOST_USER,
                [instance.user.email],
                fail_silently=True
            )
        except Exception as e:
            print(f"Signal Email Error: {e}")

    # Case 2: Jab Status Update Ho (Shortlisted/Rejected)
    else:
        if instance.status in ['Accepted', 'Rejected']:
            status_text = "Shortlisted / Accepted 🎉" if instance.status == 'Accepted' else "Not Selected"
            subject = f"Update on your application for {instance.job.title}"
            message = f"Hi {instance.user.first_name or instance.user.username},\n\nThe hiring team at {instance.job.company_name} updated your application status to: {status_text}.\n\nPlease log in to HireHub for further details."

            try:
                send_mail(
                    subject,
                    message,
                    settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else settings.EMAIL_HOST_USER,
                    [instance.user.email],
                    fail_silently=True
                )
            except Exception as e:
                print(f"Signal Email Error: {e}")