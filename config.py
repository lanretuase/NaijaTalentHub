"""
ATS CV Builder and Job Application Agent Configuration
"""
import os
from pathlib import Path

# Project Paths
PROJECT_ROOT = Path(__file__).parent
DOCUMENTS_DIR = PROJECT_ROOT / "Lanre_Joshua_Oguntuase_Documents"
OUTPUT_DIR = PROJECT_ROOT / "Generated_Applications"
TEMPLATES_DIR = PROJECT_ROOT / "Templates"
DATA_DIR = PROJECT_ROOT / "Data"
LOGS_DIR = PROJECT_ROOT / "Logs"

# Create directories if they don't exist
for directory in [OUTPUT_DIR, TEMPLATES_DIR, DATA_DIR, LOGS_DIR]:
    directory.mkdir(exist_ok=True)

# File Paths
USER_PROFILE_PATH = DATA_DIR / "user_profile.json"
JOB_TRACKER_PATH = PROJECT_ROOT / "Job_Application_Tracker.xlsx"
MASTER_CV_TEMPLATE = TEMPLATES_DIR / "master_cv_template.json"
COVER_LETTER_TEMPLATE = TEMPLATES_DIR / "cover_letter_template.json"

# Job Search Configuration
JOB_SEARCH_CONFIG = {
    "sources": {
        "linkedin": {
            "enabled": True,
            "base_url": "https://www.linkedin.com/jobs/search",
            "rate_limit": 2  # seconds between requests
        },
        "indeed": {
            "enabled": True,
            "base_url": "https://indeed.com/jobs",
            "rate_limit": 1
        },
        "reliefweb": {
            "enabled": True,
            "base_url": "https://reliefweb.int/jobs",
            "rate_limit": 1
        },
        "devex": {
            "enabled": True,
            "base_url": "https://www.devex.com/jobs",
            "rate_limit": 2
        },
        "ngo_jobs": {
            "enabled": True,
            "base_url": "https://www.ngojobsite.com",
            "rate_limit": 1
        }
    },
    "search_params": {
        "max_jobs_per_source": 50,
        "location_radius": "50km",
        "job_age_days": 7,
        "min_fit_score": 60
    }
}

# ATS Compliance Settings
ATS_SETTINGS = {
    "format": {
        "font_family": "Arial, Calibri, or Times New Roman",
        "font_size": "10-12pt",
        "margins": "0.5-1 inch",
        "line_spacing": "1.0-1.15",
        "max_pages": 2
    },
    "structure": {
        "single_column": True,
        "no_tables": True,
        "no_headers_footers": True,
        "no_graphics": True,
        "standard_headings": [
            "SUMMARY", "SKILLS", "EXPERIENCE", 
            "EDUCATION", "CERTIFICATIONS", "ACHIEVEMENTS"
        ]
    },
    "keywords": {
        "match_threshold": 0.7,
        "max_keyword_density": 0.03,
        "priority_sections": ["summary", "skills", "experience"]
    }
}

# Email Configuration
EMAIL_CONFIG = {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "use_tls": True,
    "default_subject_template": "Application – {job_title} – {user_name}",
    "signature": """
Best regards,
{user_name}
{phone}
{email}
{linkedin}
""",
    "auto_send": False  # Set to True to enable automatic sending
}

# Application Tracking
TRACKING_CONFIG = {
    "columns": [
        "Date Applied", "Company", "Job Title", "Source", "Location",
        "Recruiter Name", "Recruiter Email", "Application Method",
        "CV Version", "Cover Letter Version", "Fit Score",
        "Status", "Follow-up Date", "Response Date", "Notes"
    ],
    "status_options": [
        "Applied", "Under Review", "Interview Scheduled", 
        "Interview Completed", "Rejected", "Offer Received", "Accepted"
    ],
    "follow_up_days": 14
}

# Fit Score Calculation
FIT_SCORE_WEIGHTS = {
    "skills_match": 0.4,
    "experience_level": 0.25,
    "location_match": 0.15,
    "industry_match": 0.1,
    "keyword_density": 0.1
}

# Learning and Improvement
LEARNING_CONFIG = {
    "min_applications_for_analysis": 10,
    "success_rate_threshold": 0.15,  # 15% response rate target
    "keyword_optimization": True,
    "weekly_reports": True,
    "feedback_integration": True
}

# API Keys and Credentials (set via environment variables)
API_KEYS = {
    "openai_api_key": os.getenv("OPENAI_API_KEY"),
    "linkedin_api_key": os.getenv("LINKEDIN_API_KEY"),
    "email_password": os.getenv("EMAIL_PASSWORD"),
    "google_sheets_credentials": os.getenv("GOOGLE_SHEETS_CREDENTIALS")
}

# Rate Limiting and Ethical Guidelines
RATE_LIMITS = {
    "requests_per_minute": 30,
    "applications_per_day": 20,
    "follow_ups_per_week": 5,
    "respect_robots_txt": True,
    "user_agent": "ATS-CV-Builder/1.0 (Professional Job Application Tool)"
}

# Logging Configuration
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file_rotation": "daily",
    "max_log_files": 30
}
