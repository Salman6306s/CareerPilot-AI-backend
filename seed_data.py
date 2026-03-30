import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'careerpilot_backend.settings')
django.setup()

from users.models import Career, Application, User

def seed_data():
    # 1. Seed Careers
    careers_data = [
        {
            "title": "Senior Product Designer", 
            "company": "Google", 
            "location": "Remote",
            "description": "We are looking for a Senior Product Designer to lead our design efforts on next-gen productivity tools.",
            "requirements": ["React", "UI/UX", "Figma", "Design Systems"]
        },
        {
            "title": "Frontend Developer", 
            "company": "Microsoft", 
            "location": "Seattle",
            "description": "Join the Azure portal team and build high-performance web interfaces with React and TypeScript.",
            "requirements": ["React", "TypeScript", "HTML", "CSS", "Testing"]
        },
        {
            "title": "AI Research Scientist", 
            "company": "OpenAI", 
            "location": "San Francisco",
            "description": "Research and develop state-of-the-art large language models.",
            "requirements": ["Python", "PyTorch", "Machine Learning", "NLP"]
        },
        {
            "title": "Data Analyst", 
            "company": "Amazon", 
            "location": "New York",
            "description": "Analyze large-scale customer data to drive business decisions.",
            "requirements": ["SQL", "Python", "Tableau", "Statistics"]
        },
        {
            "title": "Mobile Engineer", 
            "company": "Apple", 
            "location": "Austin",
            "description": "Build premium iOS experiences for millions of users.",
            "requirements": ["Swift", "iOS", "SwiftUI", "Git"]
        },
        {
            "title": "Cloud Architect", 
            "company": "AWS", 
            "location": "Seattle",
            "description": "Design scalable and secure cloud architectures for global enterprises.",
            "requirements": ["AWS", "Cloud Architecture", "Networking", "Security"]
        },
        {
            "title": "Backend Engineer", 
            "company": "Netflix", 
            "location": "Los Gatos",
            "description": "Optimize our high-throughput content delivery APIs using Java and Spring Boot.",
            "requirements": ["Java", "Spring Boot", "SQL", "NoSQL", "Redis"]
        },
        {
            "title": "DevOps Engineer", 
            "company": "Meta", 
            "location": "Menlo Park",
            "description": "Automate infrastructure and ensure site reliability at scale.",
            "requirements": ["Docker", "Kubernetes", "CI/CD", "Linux", "Python"]
        },
        {
            "title": "Product Manager", 
            "company": "Uber", 
            "location": "San Francisco",
            "description": "Define the product vision and roadmap for regional mobility services.",
            "requirements": ["Product Management", "Data Analysis", "Agile", "Stakeholder Management"]
        },
        {
            "title": "Software Engineer", 
            "company": "Stripe", 
            "location": "Remote",
            "description": "Build high-reliability payment infrastructure for the internet economy.",
            "requirements": ["Ruby", "Go", "Distributed Systems", "SQL"]
        },
    ]

    for data in careers_data:
        Career.objects.update_or_create(
            title=data["title"],
            company=data["company"],
            defaults={
                "location": data["location"],
                "description": data["description"],
                "requirements": data["requirements"]
            }
        )

    print(f"Seeded {len(careers_data)} careers.")

    # 2. Seed Applications for the test user
    test_user, created = User.objects.get_or_create(
        email="test@example.com",
        defaults={
            "username": "testuser",
            "full_name": "Test User",
            "is_staff": True,
            "is_superuser": True
        }
    )
    if created:
        test_user.set_password("password123")
        test_user.save()
        print("Created test user: test@example.com / password123")

    if test_user:
        applications_data = [
            {"company": "Google", "role": "Senior Product Designer", "status": "Interview", "date": "Oct 15", "bg": "#FFE4E6", "tint": "#E11D48"},
            {"company": "Microsoft", "role": "Frontend Developer", "status": "Applied", "date": "Oct 12", "bg": "#E0E7FF", "tint": "#4338CA"},
            {"company": "Airbnb", "role": "UX Researcher", "status": "Offer", "date": "Oct 10", "bg": "#FAE8FF", "tint": "#D946EF"},
        ]

        for app in applications_data:
            Application.objects.get_or_create(
                user=test_user,
                company=app["company"],
                role=app["role"],
                status=app["status"],
                date_applied=app["date"],
                logo_bg=app["bg"],
                logo_tint=app["tint"]
            )
        print(f"Seeded {len(applications_data)} applications for test user.")

if __name__ == "__main__":
    seed_data()
