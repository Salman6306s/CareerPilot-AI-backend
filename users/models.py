from django.contrib.auth.models import AbstractUser
from django.db import models

class Skill(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name

class User(AbstractUser):
    # Use email instead of username for login
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=255, blank=True)
    
    # Dashboard stats
    resume_score = models.IntegerField(default=0)
    profile_views = models.IntegerField(default=0)
    applications_count = models.IntegerField(default=0)
    
    # New fields
    resume = models.FileField(upload_to='resumes/', null=True, blank=True)
    skills = models.ManyToManyField(Skill, blank=True)
    
    # Set email as username field
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'full_name']

    def __str__(self):
        return self.email

class Career(models.Model):
    title = models.CharField(max_length=255)
    company = models.CharField(max_length=255)
    location = models.CharField(max_length=255)
    logo_url = models.URLField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    requirements = models.JSONField(default=list)  # List of skills/keywords required
    
    def __str__(self):
        return f"{self.title} at {self.company}"


class Resume(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resumes')
    file = models.FileField(upload_to='resumes/')
    score = models.IntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    strengths = models.JSONField(default=list)
    improvements = models.JSONField(default=list)
    keywords = models.JSONField(default=list)

    def __str__(self):
        return f"Resume of {self.user.email} uploaded at {self.uploaded_at}"

class Application(models.Model):
    STATUS_CHOICES = [
        ('Applied', 'Applied'),
        ('Interview', 'Interview'),
        ('Offer', 'Offer'),
        ('Rejected', 'Rejected'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    company = models.CharField(max_length=255)
    role = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Applied')
    date_applied = models.CharField(max_length=50) # Matching frontend "Oct 15" format for simplicity
    logo_bg = models.CharField(max_length=20, default="#F1F5F9") # Hex color
    logo_tint = models.CharField(max_length=20, default="#475569") # Hex color

    def __str__(self):
        return f"{self.role} at {self.company} ({self.user.email})"
