from django.contrib import admin
from .models import User, CandidateProfile, EmployerProfile, Profile

admin.site.register(User)
admin.site.register(CandidateProfile)
admin.site.register(EmployerProfile)
admin.site.register(Profile)