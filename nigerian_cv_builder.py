"""
Nigerian CV Builder - ATS-Compliant CV Generation for Nigerian Job Market
Tailored specifically for Nigerian employers and ATS systems
"""
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import re
from pathlib import Path

@dataclass
class NigerianProfile:
    """Nigerian professional profile structure"""
    # Personal Information
    full_name: str
    email: str
    phone: str
    location: str  # Nigerian state/city
    linkedin_url: str = ""
    
    # Professional Summary
    professional_title: str = ""
    career_objective: str = ""
    years_experience: int = 0
    
    # Skills (Nigerian market focused)
    technical_skills: List[str] = None
    soft_skills: List[str] = None
    languages: List[Dict[str, str]] = None  # [{"language": "English", "proficiency": "Native"}]
    
    # Education (Nigerian institutions)
    education: List[Dict[str, Any]] = None
    certifications: List[Dict[str, Any]] = None
    
    # Experience
    work_experience: List[Dict[str, Any]] = None
    
    # Nigerian-specific
    nysc_status: str = ""  # Completed, Exempted, In Progress, Not Applicable
    state_of_origin: str = ""
    nationality: str = "Nigerian"
    
    def __post_init__(self):
        if self.technical_skills is None:
            self.technical_skills = []
        if self.soft_skills is None:
            self.soft_skills = []
        if self.languages is None:
            self.languages = [{"language": "English", "proficiency": "Fluent"}]
        if self.education is None:
            self.education = []
        if self.certifications is None:
            self.certifications = []
        if self.work_experience is None:
            self.work_experience = []

class NigerianCVBuilder:
    """Build ATS-compliant CVs optimized for Nigerian job market"""
    
    def __init__(self):
        # Nigerian universities and institutions
        self.nigerian_universities = [
            "University of Lagos", "University of Ibadan", "Ahmadu Bello University",
            "University of Nigeria, Nsukka", "Obafemi Awolowo University",
            "University of Benin", "University of Jos", "Bayero University",
            "Federal University of Technology, Akure", "Covenant University",
            "Babcock University", "American University of Nigeria"
        ]
        
        # Nigerian professional certifications
        self.nigerian_certifications = [
            "ICAN", "CIPM", "CIS", "COREN", "NBA", "NIM", "NIMN", "APCON",
            "IODN", "ISPON", "NIESV", "NSE", "CIIN", "ACIB"
        ]
        
        # Nigerian industry keywords
        self.industry_keywords = {
            "Banking & Finance": [
                "core banking", "risk management", "credit analysis", "forex",
                "treasury", "compliance", "KYC", "AML", "CBN regulations",
                "IFRS", "Basel III", "microfinance", "fintech"
            ],
            "Oil & Gas": [
                "upstream", "downstream", "midstream", "drilling", "production",
                "reservoir engineering", "HSE", "DPR", "NNPC", "petroleum",
                "refinery", "pipeline", "LNG", "crude oil"
            ],
            "Technology": [
                "software development", "web development", "mobile apps",
                "database management", "cloud computing", "cybersecurity",
                "data analysis", "AI/ML", "blockchain", "fintech"
            ],
            "Telecommunications": [
                "network engineering", "RF optimization", "fiber optics",
                "VAS", "billing systems", "NCC regulations", "spectrum",
                "base stations", "switching", "transmission"
            ],
            "Healthcare": [
                "clinical practice", "patient care", "medical records",
                "pharmacy", "laboratory", "radiology", "MDCN", "PCN",
                "public health", "epidemiology"
            ]
        }
        
        # ATS-friendly formatting rules
        self.ats_rules = {
            "fonts": ["Arial", "Calibri", "Times New Roman", "Helvetica"],
            "font_size": {"min": 10, "max": 12, "headers": 14},
            "margins": {"top": 1, "bottom": 1, "left": 1, "right": 1},
            "avoid": ["tables", "text boxes", "headers/footers", "graphics", "columns"]
        }
    
    def generate_cv(self, profile: NigerianProfile, target_job: Dict[str, Any] = None) -> str:
        """Generate ATS-compliant CV for Nigerian job market"""
        cv_content = []
        
        # Header Section
        cv_content.append(self._generate_header(profile))
        
        # Professional Summary
        cv_content.append(self._generate_professional_summary(profile, target_job))
        
        # Core Competencies/Skills
        cv_content.append(self._generate_skills_section(profile, target_job))
        
        # Professional Experience
        cv_content.append(self._generate_experience_section(profile, target_job))
        
        # Education
        cv_content.append(self._generate_education_section(profile))
        
        # Certifications
        if profile.certifications:
            cv_content.append(self._generate_certifications_section(profile))
        
        # Additional Information (Nigerian-specific)
        cv_content.append(self._generate_additional_info(profile))
        
        return "\n\n".join(cv_content)
    
    def _generate_header(self, profile: NigerianProfile) -> str:
        """Generate CV header with contact information"""
        header = f"{profile.full_name.upper()}\n"
        header += f"{profile.professional_title}\n" if profile.professional_title else ""
        header += f"Email: {profile.email}\n"
        header += f"Phone: {profile.phone}\n"
        header += f"Location: {profile.location}\n"
        if profile.linkedin_url:
            header += f"LinkedIn: {profile.linkedin_url}\n"
        
        return header
    
    def _generate_professional_summary(self, profile: NigerianProfile, target_job: Dict[str, Any] = None) -> str:
        """Generate professional summary optimized for target job"""
        section = "PROFESSIONAL SUMMARY\n" + "="*50 + "\n"
        
        if profile.career_objective:
            summary = profile.career_objective
        else:
            # Generate dynamic summary based on experience
            summary = f"Results-driven {profile.professional_title} with {profile.years_experience}+ years of experience "
            
            if target_job:
                industry = target_job.get('industry', '')
                if industry in self.industry_keywords:
                    key_skills = self.industry_keywords[industry][:3]
                    summary += f"in {industry.lower()}, specializing in {', '.join(key_skills)}. "
            
            summary += "Proven track record of delivering exceptional results and contributing to organizational growth. "
            summary += "Seeking to leverage expertise and drive innovation in a challenging role."
        
        # Add keyword optimization for target job
        if target_job:
            summary = self._optimize_with_keywords(summary, target_job)
        
        section += summary
        return section
    
    def _generate_skills_section(self, profile: NigerianProfile, target_job: Dict[str, Any] = None) -> str:
        """Generate skills section with Nigerian market focus"""
        section = "CORE COMPETENCIES\n" + "="*50 + "\n"
        
        all_skills = []
        
        # Technical Skills
        if profile.technical_skills:
            all_skills.extend(profile.technical_skills)
        
        # Soft Skills
        if profile.soft_skills:
            all_skills.extend(profile.soft_skills)
        
        # Add industry-specific skills if targeting specific job
        if target_job and target_job.get('industry') in self.industry_keywords:
            industry_skills = self.industry_keywords[target_job['industry']]
            # Add relevant industry skills that match user's background
            for skill in industry_skills[:5]:
                if skill.lower() not in [s.lower() for s in all_skills]:
                    all_skills.append(skill.title())
        
        # Format skills in bullet points
        skills_text = ""
        for i, skill in enumerate(all_skills):
            if i % 3 == 0 and i > 0:
                skills_text += "\n"
            skills_text += f"• {skill}    "
        
        section += skills_text.strip()
        return section
    
    def _generate_experience_section(self, profile: NigerianProfile, target_job: Dict[str, Any] = None) -> str:
        """Generate professional experience section"""
        section = "PROFESSIONAL EXPERIENCE\n" + "="*50 + "\n"
        
        if not profile.work_experience:
            section += "Fresh Graduate - Ready to begin professional career"
            return section
        
        for exp in profile.work_experience:
            # Job Title and Company
            section += f"{exp.get('title', '').upper()}\n"
            section += f"{exp.get('company', '')} | {exp.get('location', '')}\n"
            section += f"{exp.get('start_date', '')} - {exp.get('end_date', 'Present')}\n\n"
            
            # Responsibilities and Achievements
            if exp.get('responsibilities'):
                for responsibility in exp['responsibilities']:
                    section += f"• {responsibility}\n"
            
            if exp.get('achievements'):
                section += "\nKey Achievements:\n"
                for achievement in exp['achievements']:
                    section += f"• {achievement}\n"
            
            section += "\n"
        
        return section.strip()
    
    def _generate_education_section(self, profile: NigerianProfile) -> str:
        """Generate education section with Nigerian institutions"""
        section = "EDUCATION\n" + "="*50 + "\n"
        
        if not profile.education:
            section += "Education details to be provided"
            return section
        
        for edu in profile.education:
            section += f"{edu.get('degree', '').upper()}\n"
            section += f"{edu.get('institution', '')}\n"
            section += f"Graduation Year: {edu.get('year', '')}\n"
            
            if edu.get('grade'):
                section += f"Grade: {edu.get('grade')}\n"
            
            if edu.get('relevant_courses'):
                section += f"Relevant Coursework: {', '.join(edu['relevant_courses'])}\n"
            
            section += "\n"
        
        return section.strip()
    
    def _generate_certifications_section(self, profile: NigerianProfile) -> str:
        """Generate certifications section"""
        section = "PROFESSIONAL CERTIFICATIONS\n" + "="*50 + "\n"
        
        for cert in profile.certifications:
            section += f"• {cert.get('name', '')}"
            if cert.get('issuer'):
                section += f" - {cert.get('issuer')}"
            if cert.get('year'):
                section += f" ({cert.get('year')})"
            section += "\n"
        
        return section.strip()
    
    def _generate_additional_info(self, profile: NigerianProfile) -> str:
        """Generate additional information section (Nigerian-specific)"""
        section = "ADDITIONAL INFORMATION\n" + "="*50 + "\n"
        
        # NYSC Status
        if profile.nysc_status:
            section += f"NYSC Status: {profile.nysc_status}\n"
        
        # Languages
        if profile.languages:
            languages_text = "Languages: "
            lang_list = []
            for lang in profile.languages:
                lang_list.append(f"{lang['language']} ({lang.get('proficiency', 'Fluent')})")
            languages_text += ", ".join(lang_list)
            section += languages_text + "\n"
        
        # Nationality and State of Origin
        section += f"Nationality: {profile.nationality}\n"
        if profile.state_of_origin:
            section += f"State of Origin: {profile.state_of_origin}\n"
        
        return section.strip()
    
    def _optimize_with_keywords(self, text: str, target_job: Dict[str, Any]) -> str:
        """Optimize text with job-specific keywords"""
        if not target_job:
            return text
        
        # Extract keywords from job description and requirements
        job_text = f"{target_job.get('description', '')} {target_job.get('requirements', '')}"
        
        # Common Nigerian job keywords to include
        nigerian_keywords = [
            "team player", "result-oriented", "self-motivated", "analytical",
            "problem-solving", "communication skills", "leadership",
            "project management", "customer service", "attention to detail"
        ]
        
        # Add relevant keywords naturally to the text
        for keyword in nigerian_keywords[:3]:
            if keyword.lower() not in text.lower():
                text += f" Strong {keyword} abilities."
        
        return text
    
    def calculate_ats_score(self, cv_content: str) -> Dict[str, Any]:
        """Calculate ATS compatibility score"""
        score = 100
        issues = []
        
        # Check for ATS-unfriendly elements
        if any(word in cv_content.lower() for word in ['table', 'column', 'header', 'footer']):
            score -= 20
            issues.append("Contains ATS-unfriendly formatting elements")
        
        # Check for contact information
        if not re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', cv_content):
            score -= 15
            issues.append("Missing email address")
        
        if not re.search(r'\+?234[0-9]{10}|\+?[0-9]{11}', cv_content):
            score -= 10
            issues.append("Missing or invalid phone number")
        
        # Check for key sections
        required_sections = ['experience', 'education', 'skills', 'summary']
        for section in required_sections:
            if section.lower() not in cv_content.lower():
                score -= 15
                issues.append(f"Missing {section} section")
        
        return {
            'score': max(score, 0),
            'issues': issues,
            'recommendations': self._get_recommendations(issues)
        }
    
    def _get_recommendations(self, issues: List[str]) -> List[str]:
        """Get recommendations based on ATS issues"""
        recommendations = []
        
        if "Missing email address" in issues:
            recommendations.append("Add a professional email address")
        
        if "Missing or invalid phone number" in issues:
            recommendations.append("Include a valid Nigerian phone number")
        
        if "ATS-unfriendly formatting" in issues:
            recommendations.append("Use simple formatting without tables or columns")
        
        if any("Missing" in issue for issue in issues):
            recommendations.append("Include all essential CV sections")
        
        return recommendations
    
    def export_to_formats(self, cv_content: str, filename: str) -> Dict[str, str]:
        """Export CV to multiple formats"""
        formats = {}
        
        # Plain text format
        txt_filename = f"{filename}.txt"
        with open(txt_filename, 'w', encoding='utf-8') as f:
            f.write(cv_content)
        formats['txt'] = txt_filename
        
        # JSON format for API integration
        json_filename = f"{filename}.json"
        cv_data = {
            'content': cv_content,
            'generated_date': datetime.now().isoformat(),
            'format': 'nigerian_ats_optimized'
        }
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(cv_data, f, indent=2, ensure_ascii=False)
        formats['json'] = json_filename
        
        return formats

# Example usage and testing
if __name__ == "__main__":
    # Create sample Nigerian profile
    profile = NigerianProfile(
        full_name="Adebayo Olumide Johnson",
        email="adebayo.johnson@email.com",
        phone="+2348123456789",
        location="Lagos, Nigeria",
        linkedin_url="linkedin.com/in/adebayo-johnson",
        professional_title="Software Developer",
        career_objective="Passionate software developer with 3+ years experience in web development and mobile applications. Seeking to contribute technical expertise to innovative projects in Nigeria's growing tech ecosystem.",
        years_experience=3,
        technical_skills=["Python", "Django", "JavaScript", "React", "SQL", "Git"],
        soft_skills=["Team Leadership", "Problem Solving", "Communication", "Project Management"],
        nysc_status="Completed",
        state_of_origin="Ogun State",
        education=[{
            "degree": "Bachelor of Science in Computer Science",
            "institution": "University of Lagos",
            "year": "2020",
            "grade": "Second Class Upper",
            "relevant_courses": ["Data Structures", "Software Engineering", "Database Systems"]
        }],
        work_experience=[{
            "title": "Junior Software Developer",
            "company": "TechStart Nigeria Ltd",
            "location": "Lagos",
            "start_date": "January 2021",
            "end_date": "Present",
            "responsibilities": [
                "Developed and maintained web applications using Django and React",
                "Collaborated with cross-functional teams to deliver projects on time",
                "Implemented responsive designs for mobile and desktop platforms"
            ],
            "achievements": [
                "Reduced application load time by 40% through code optimization",
                "Led development of customer portal serving 1000+ users",
                "Mentored 2 junior developers in best practices"
            ]
        }],
        certifications=[{
            "name": "AWS Certified Developer",
            "issuer": "Amazon Web Services",
            "year": "2023"
        }]
    )
    
    # Target job for optimization
    target_job = {
        "title": "Senior Software Developer",
        "industry": "Technology",
        "description": "We are looking for a senior software developer with experience in Python, Django, and cloud technologies...",
        "requirements": "Bachelor's degree in Computer Science, 3+ years experience, strong problem-solving skills"
    }
    
    # Generate CV
    cv_builder = NigerianCVBuilder()
    cv_content = cv_builder.generate_cv(profile, target_job)
    
    print("Generated Nigerian CV:")
    print("=" * 80)
    print(cv_content)
    print("=" * 80)
    
    # Calculate ATS score
    ats_score = cv_builder.calculate_ats_score(cv_content)
    print(f"\nATS Compatibility Score: {ats_score['score']}/100")
    
    if ats_score['issues']:
        print("\nIssues Found:")
        for issue in ats_score['issues']:
            print(f"- {issue}")
    
    if ats_score['recommendations']:
        print("\nRecommendations:")
        for rec in ats_score['recommendations']:
            print(f"- {rec}")
    
    # Export to files
    formats = cv_builder.export_to_formats(cv_content, "adebayo_johnson_cv")
    print(f"\nCV exported to: {list(formats.values())}")
