"""
URL configuration for careerpilot_backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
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
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from users.web_views import (
    web_login, web_logout, web_dashboard, web_careers, 
    web_portfolio, web_upload_resume, web_resume_insights, web_job_detail,
    web_add_career
)

urlpatterns = [
    path('', web_login, name='web_home'),
    path('login/', web_login, name='web_login'),
    path('logout/', web_logout, name='web_logout'),
    path('dashboard/', web_dashboard, name='web_dashboard'),
    path('careers/', web_careers, name='web_careers'),
    path('careers/add/', web_add_career, name='web_add_career'),
    path('careers/<int:career_id>/', web_job_detail, name='web_job_detail'),
    path('portfolio/', web_portfolio, name='web_portfolio'),
    path('upload-resume/', web_upload_resume, name='web_upload_resume'),
    path('resume-insights/', web_resume_insights, name='web_resume_insights'),
    
    path('admin/', admin.site.core_api_urls if hasattr(admin.site, 'core_api_urls') else admin.site.urls), # standard admin.site.urls
    path('api/users/', include('users.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
