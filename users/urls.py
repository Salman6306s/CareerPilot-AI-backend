from django.urls import path
from .views import (
    RegisterView, LoginView, DashboardView, SkillListView, UpdateSkillsView, 
    ResumeUploadView, LatestResumeView, CareerListView, ApplicationListView,
    UserProfileView, ApplyToJobView
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    path('skills/', SkillListView.as_view(), name='skill-list'),
    path('update-skills/', UpdateSkillsView.as_view(), name='update-skills'),
    path('upload-resume/', ResumeUploadView.as_view(), name='upload-resume'),
    path('latest-resume/', LatestResumeView.as_view(), name='latest-resume'),
    path('careers/', CareerListView.as_view(), name='career-list'),
    path('applications/', ApplicationListView.as_view(), name='application-list'),
    path('profile/', UserProfileView.as_view(), name='user-profile'),
    path('apply-to-job/', ApplyToJobView.as_view(), name='apply-to-job'),
]

