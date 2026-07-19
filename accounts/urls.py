from django.urls import path
from django.contrib.auth import views as auth_views
from jobs.views import register # accounts ki jagah jobs ka view import kiya

urlpatterns = [
    path('register/', register, name='register'), # Yahan 'register' use kiya
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]