"""
URL configuration for badgeadmin project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include("dashboard.urls")),
    path('gamification/', include("gamification.urls")),
    path('badge/', include("badge.urls")),
    path('task/', include("task.urls")),
    path('event/', include("event.urls")),
    path('student/', include("student.urls")),
    path('studentid/', include("studentid.urls")),
    path('accounts/', include('allauth.urls')),
    path('accounts/password_change/', auth_views.PasswordChangeView.as_view(template_name="account/password_change_form.html"), name='password_change'),
    path('accounts/password_change/done/', auth_views.PasswordChangeDoneView.as_view(template_name="account/password_change_done.html"), name='password_change_done'),
    path('accounts/local/login', auth_views.LoginView.as_view(template_name='account/local_login.html'), name='local_login'),
]
