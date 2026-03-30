import os
from rest_framework import generics, status

from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from .serializers import (
    UserRegisterSerializer, UserLoginSerializer, CareerSerializer, 
    DashboardDataSerializer, SkillSerializer, UpdateSkillsSerializer, 
    ResumeUploadSerializer, ResumeSerializer, ApplicationSerializer,
    UserProfileSerializer
)
from .models import Career, User, Skill, Resume, Application
from django.contrib.auth import login

class RegisterView(generics.CreateAPIView):
    serializer_class = UserRegisterSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                "user": {
                    "email": user.email,
                    "full_name": user.full_name,
                    "id": user.id,
                    "has_resume": bool(user.resume),
                    "has_skills": user.skills.exists()
                },
                "message": "User registered successfully"
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LoginView(generics.GenericAPIView):
    serializer_class = UserLoginSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data
            login(request, user)
            return Response({
                "user": {
                    "email": user.email,
                    "full_name": user.full_name,
                    "id": user.id,
                    "has_resume": bool(user.resume),
                    "has_skills": user.skills.exists()
                },
                "message": "Login successful"
            })

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class DashboardView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        user = request.user
        recommended_careers = Career.objects.all()[:5] # Mocking recommendation for now
        
        data = {
            "full_name": user.full_name or user.username,
            "resume_score": user.resume_score,
            "profile_views": user.profile_views,
            "applications_count": user.applications.count(),
            "recommended_careers": CareerSerializer(recommended_careers, many=True, context={'request': request}).data
        }
        return Response(data)

class SkillListView(generics.ListAPIView):
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer
    permission_classes = [IsAuthenticated]

class UpdateSkillsView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UpdateSkillsSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.update_user_skills(request.user)
            return Response({"message": "Skills updated successfully"})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

from .utils import analyze_resume

class ResumeUploadView(generics.CreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ResumeSerializer
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request, *args, **kwargs):
        # We manually handle the save to include AI insights
        file_obj = request.FILES.get('resume')
        if not file_obj:
            return Response({"error": "No resume file provided"}, status=status.HTTP_400_BAD_REQUEST)

        # Temporary save to a local path for analysis (shared memory or disk)
        from django.core.files.storage import default_storage
        temp_file_path = default_storage.save(f"tmp_{file_obj.name}", file_obj)
        full_temp_path = default_storage.path(temp_file_path)
        
        # Realistic AI analysis using our new engine
        analysis = analyze_resume(full_temp_path)
        
        # Clean up temp file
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
        
        # Also update the user's primary resume field and score for the dashboard
        request.user.resume = file_obj
        request.user.resume_score = analysis['score']
        request.user.save()

        
        serializer = self.get_serializer(resume)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class LatestResumeView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ResumeSerializer

    def get_object(self):
        return Resume.objects.filter(user=self.request.user).order_by('-uploaded_at').first()

    def get(self, request, *args, **kwargs):
        resume = self.get_object()
        if not resume:
            return Response({"error": "No resume found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = self.get_serializer(resume)
        return Response(serializer.data)

class CareerListView(generics.ListAPIView):
    queryset = Career.objects.all()
    serializer_class = CareerSerializer
    permission_classes = [IsAuthenticated]

class ApplicationListView(generics.ListAPIView):
    serializer_class = ApplicationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Application.objects.filter(user=self.request.user)

class ApplyToJobView(generics.CreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ApplicationSerializer

    def post(self, request, *args, **kwargs):
        career_id = request.data.get('career_id')
        if not career_id:
            return Response({"error": "career_id is required"}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            career = Career.objects.get(id=career_id)
        except Career.DoesNotExist:
            return Response({"error": "Career not found"}, status=status.HTTP_404_NOT_FOUND)
            
        # Check if already applied
        if Application.objects.filter(user=request.user, company=career.company, role=career.title).exists():
            return Response({"message": "Already applied to this job"}, status=status.HTTP_200_OK)
            
        import datetime
        day = datetime.datetime.now().strftime("%b %d") # e.g., "Oct 15"
        
        application = Application.objects.create(
            user=request.user,
            company=career.company,
            role=career.title,
            status='Applied',
            date_applied=day,
            logo_bg="#F1F5F9", # Default colors
            logo_tint="#475569"
        )
        
        return Response(ApplicationSerializer(application).data, status=status.HTTP_201_CREATED)

class UserProfileView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UserProfileSerializer

    def get_object(self):
        return self.request.user
