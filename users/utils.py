import os
from pypdf import PdfReader
import re

def extract_text_from_pdf(file_path):
    """Extracts text from a PDF file using pypdf."""
    try:
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        print(f"Error extracting text from PDF: {e}")
        return ""

def analyze_resume(file_path):
    """Analyzes the resume content and returns a score and insights."""
    text = ""
    if file_path.lower().endswith('.pdf'):
        text = extract_text_from_pdf(file_path)
    
    # Predefined lists for analysis
    technical_skills = [
        "python", "java", "kotlin", "javascript", "react", "node", "sql", "nosql", 
        "aws", "azure", "docker", "kubernetes", "git", "agile", "jira", "ci/cd",
        "machine learning", "ai", "data science", "swift", "flutter", "dart",
        "c++", "c#", "ruby", "php", "go", "rust", "typescript", "html", "css",
        "android", "ios", "django", "flask", "spring", "backend", "frontend"
    ]
    
    soft_skills = [
        "communication", "teamwork", "leadership", "problem solving", "adaptability",
        "critical thinking", "time management", "creativity", "collaboration",
        "project management", "organized", "detailed", "initiative"
    ]
    
    action_verbs = [
        "led", "managed", "developed", "designed", "implemented", "increased",
        "created", "organized", "coordinated", "improved", "launched", "researched"
    ]
    
    sections = [
        "education", "experience", "work history", "skills", "projects", 
        "summary", "profile", "contact"
    ]
    
    # Base analysis
    found_tech = [s for s in technical_skills if re.search(r'\b' + re.escape(s) + r'\b', text, re.I)]
    found_soft = [s for s in soft_skills if re.search(r'\b' + re.escape(s) + r'\b', text, re.I)]
    found_sections = [s for s in sections if re.search(r'\b' + re.escape(s) + r'\b', text, re.I)]
    found_verbs = [v for v in action_verbs if re.search(r'\b' + re.escape(v) + r'\b', text, re.I)]

    keyword_score = min(len(found_tech) * 5 + len(found_soft) * 3, 40)
    section_score = min(len(found_sections) * 5, 30)
    verb_score = min(len(found_verbs) * 4, 30)
    total_score = keyword_score + section_score + verb_score

    # ATS-Specific Checks
    ats_score = 0
    ats_insights = []
    
    # 1. Text Content (Is it readable?)
    if len(text.strip()) < 50:
        ats_insights.append("Low Text Content: Your resume might be image-based or too brief for ATS to parse.")
    else:
        ats_score += 30
        
    # 2. Standard Section Headers
    standard_headers = ["experience", "education", "skills", "summary"]
    found_std_headers = [h for h in standard_headers if h in found_sections]
    if len(found_std_headers) >= 3:
        ats_score += 30
    else:
        missing_std = [h.capitalize() for h in standard_headers if h not in found_std_headers]
        ats_insights.append(f"Non-Standard Headers: Use clear headers like {', '.join(missing_std)}.")
        
    # 3. Keyword Density
    if keyword_score >= 20:
        ats_score += 40
    else:
        ats_score += (keyword_score / 20) * 40
        ats_insights.append("Keyword Density: Add more industry-specific technical skills to match ATS filters.")

    # Calculate final combined score
    final_score = int((total_score * 0.6) + (ats_score * 0.4))
    
    # Ensure a baseline score for empty files
    if final_score < 20 and len(text.strip()) > 10:
        final_score = 35 + (len(text) % 15)
    elif len(text.strip()) <= 10:
        final_score = 15
        
    # Generate Insights
    strengths = []
    if ats_score >= 80:
        strengths.append("High ATS Readability: Your resume format is easily parsable by automated systems.")
    if len(found_tech) >= 5:
        strengths.append(f"Strong Technical Profile: Found {len(found_tech)} relevant technology keywords.")
    if len(found_verbs) >= 4:
        strengths.append("High Impact Language: Used strong action verbs to describe accomplishments.")
    
    if not strengths:
        strengths.append("Standard Formatting: Content is organized in a readable manner.")
        
    improvements = ats_insights # Prioritize ATS insights in the improvements list
    if "projects" not in found_sections and len(improvements) < 3:
        improvements.append("Missing Projects: Add a projects section to demonstrate hands-on work.")
    if len(found_verbs) < 3 and len(improvements) < 4:
        improvements.append("Passive Tone: Use more action verbs like 'Led', 'Created', or 'Optimized'.")
        
    keywords = found_tech[:3] + found_soft[:2]
    if not keywords:
        keywords = ["Resume", "Professional", "Experience"]

    return {
        "score": int(final_score),
        "strengths": strengths,
        "improvements": improvements,
        "keywords": [k.capitalize() for k in keywords]
    }
