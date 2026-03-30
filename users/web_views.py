from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import User, Career, Application, Resume


def web_login(request):
    if request.user.is_authenticated:
        return redirect('web_dashboard')
        
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'register':
            email = request.POST.get('email')
            password = request.POST.get('password')
            full_name = request.POST.get('full_name')
            
            if User.objects.filter(email=email).exists():
                messages.error(request, "Email already registered.")
            else:
                user = User.objects.create_user(username=email, email=email, password=password, full_name=full_name)
                login(request, user)
                request.session['user_token'] = 'session-based' # For base.html
                return redirect('web_upload_resume')
                
        elif action == 'login':
            email = request.POST.get('email')
            password = request.POST.get('password')
            user = authenticate(request, username=email, password=password)
            if user is not None:
                login(request, user)
                request.session['user_token'] = 'session-based'
                
                if not user.resume:
                    return redirect('web_upload_resume')
                return redirect('web_dashboard')
            else:
                messages.error(request, "Invalid email or password.")
                
    return render(request, 'login.html')

def web_logout(request):
    logout(request)
    if 'user_token' in request.session:
        del request.session['user_token']
    return redirect('web_login')

@login_required(login_url='web_login')
def web_dashboard(request):
    user = request.user
    if not user.resume:
        return redirect('web_upload_resume')
        
    recommended_careers = Career.objects.all()[:5]
    
    context = {
        'user': user,
        'careers': recommended_careers,
    }
    return render(request, 'dashboard.html', context)

@login_required(login_url='web_login')
def web_careers(request):
    careers = Career.objects.all()
    context = {
        'careers': careers
    }
    return render(request, 'careers.html', context)

@login_required(login_url='web_login')
def web_add_career(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        company = request.POST.get('company')
        location = request.POST.get('location')
        description = request.POST.get('description')
        requirements_str = request.POST.get('requirements', '')
        
        # Split requirements into a list and trim whitespace
        requirements = [r.strip() for r in requirements_str.split(',') if r.strip()]
        
        Career.objects.create(
            title=title,
            company=company,
            location=location,
            description=description,
            requirements=requirements
        )
        
        messages.success(request, f"New career '{title}' added successfully!")
        return redirect('web_careers')
        
    return render(request, 'add_career.html')

@login_required(login_url='web_login')
def web_job_detail(request, career_id):
    career = get_object_or_404(Career, id=career_id)
    
    if request.method == 'POST':
        # Apply logic
        import datetime
        day = datetime.datetime.now().strftime("%b %d")
        
        if not Application.objects.filter(user=request.user, company=career.company, role=career.title).exists():
            Application.objects.create(
                user=request.user,
                company=career.company,
                role=career.title,
                status='Applied',
                date_applied=day,
                logo_bg="#F1F5F9",
                logo_tint="#475569"
            )
            messages.success(request, f"Successfully applied to {career.company}!")
        else:
            messages.warning(request, "You have already applied to this job.")
        return redirect('web_careers')
            
    return render(request, 'job_detail.html', {'career': career})

@login_required(login_url='web_login')
def web_portfolio(request):
    user = request.user
    context = {
        'user': user,
        'skills': user.skills.all(),
    }
    return render(request, 'portfolio.html', context)

@login_required(login_url='web_login')
def web_upload_resume(request):
    if request.method == 'POST' and request.FILES.get('resume'):
        from .utils import analyze_resume
        from django.core.files.storage import default_storage
        import os
        
        file_obj = request.FILES['resume']
        temp_file_path = default_storage.save(f"tmp_{file_obj.name}", file_obj)
        full_temp_path = default_storage.path(temp_file_path)
        
        analysis = analyze_resume(full_temp_path)
        
        if os.path.exists(full_temp_path):
            os.remove(full_temp_path)
            
        resume = Resume.objects.create(
            user=request.user,
            file=file_obj,
            score=analysis['score'],
            strengths=analysis['strengths'],
            improvements=analysis['improvements'],
            keywords=analysis['keywords']
        )
        
        request.user.resume = file_obj
        request.user.resume_score = analysis['score']
        request.user.save()
        
        messages.success(request, "Resume uploaded and analyzed successfully!")
        return redirect('web_resume_insights')
        
    return render(request, 'upload_resume.html')

@login_required(login_url='web_login')
def web_resume_insights(request):
    resume = Resume.objects.filter(user=request.user).order_by('-uploaded_at').first()
    context = {
        'resume': resume
    }
    return render(request, 'resume_insights.html', context)
