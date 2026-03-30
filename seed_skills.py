import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'careerpilot_backend.settings')
django.setup()

from users.models import Skill

skills = [
    "Product Design", "UX Research", "Figma", "Prototyping", "React",
    "TypeScript", "Tailwind CSS", "Node.js", "Python", "Data Analysis",
    "Machine Learning", "SQL", "Project Management", "Agile", "Scrum",
    "Leadership", "Mobile Engineering", "Cloud Computing", "UI Design",
    "DevOps", "Java", "Kotlin", "Swift", "Flutter"
]

for skill_name in skills:
    Skill.objects.get_or_create(name=skill_name)
    print(f"Added skill: {skill_name}")
