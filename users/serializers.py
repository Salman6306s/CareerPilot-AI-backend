from rest_framework import serializers
from .models import User, Career, Skill, Resume, Application
from django.contrib.auth import authenticate

class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('email', 'password', 'full_name', 'username')

    def create(self, validated_data):
        user = User.objects.create_user(
            email=validated_data['email'],
            username=validated_data.get('username', validated_data['email']),
            password=validated_data['password'],
            full_name=validated_data.get('full_name', '')
        )
        return user

class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(username=data.get('email'), password=data.get('password'))
        if user and user.is_active:
            return user
        raise serializers.ValidationError("Incorrect Credentials")


class CareerSerializer(serializers.ModelSerializer):
    match_score = serializers.SerializerMethodField()

    class Meta:
        model = Career
        fields = ['id', 'title', 'company', 'location', 'logo_url', 'description', 'requirements', 'match_score']

    def get_match_score(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return 0
        
        user_skills = set(request.user.skills.values_list('name', flat=True))
        # Also include keywords from the latest resume if available
        latest_resume = Resume.objects.filter(user=request.user).order_by('-uploaded_at').first()
        if latest_resume:
            user_skills.update(latest_resume.keywords)
        
        if not user_skills:
            return 0
            
        job_requirements = set(obj.requirements)
        if not job_requirements:
            return 70 # Baseline for jobs with no specific requirements listed
            
        matched = user_skills.intersection(job_requirements)
        score = int((len(matched) / len(job_requirements)) * 100)
        
        # Add a bit of randomness/baseline to make it look "AI"
        return min(max(score, 60 if matched else 40), 98)


class DashboardDataSerializer(serializers.Serializer):
    full_name = serializers.CharField()
    resume_score = serializers.IntegerField()
    profile_views = serializers.IntegerField()
    applications_count = serializers.IntegerField()
    recommended_careers = CareerSerializer(many=True)

class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ['id', 'name']

class UpdateSkillsSerializer(serializers.Serializer):
    skill_names = serializers.ListField(child=serializers.CharField())

    def update_user_skills(self, user):
        skill_names = self.validated_data['skill_names']
        skills = []
        for name in skill_names:
            skill, _ = Skill.objects.get_or_create(name=name)
            skills.append(skill)
        user.skills.set(skills)
        return user

class ResumeUploadSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['resume']

class ResumeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resume
        fields = ['id', 'file', 'score', 'uploaded_at', 'strengths', 'improvements', 'keywords']

class ApplicationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = '__all__'

class UserProfileSerializer(serializers.ModelSerializer):
    skills = SkillSerializer(many=True, read_only=True)
    
    class Meta:
        model = User
        fields = ('email', 'full_name', 'username', 'resume_score', 'profile_views', 'skills')
