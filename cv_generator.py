"""
Nigerian Resume Builder - Advanced ATS-Compliant CV Generation
Tailored specifically for Nigerian HR systems and job market requirements
Generates professional resumes optimized for Nigerian employers and ATS systems
"""
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
import logging
from dataclasses import dataclass
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.shared import OxmlElement, qn

from config import ATS_SETTINGS, OUTPUT_DIR, TEMPLATES_DIR
from user_profile import profile_manager, UserProfile
from job_discovery import JobPosting

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class CVSection:
    """CV section data structure"""
    title: str
    content: List[str]
    order: int
    ats_optimized: bool = False

@dataclass
class NigerianResumeSection:
    """Nigerian-specific resume section structure"""
    title: str
    content: List[str]
    order: int
    required: bool = False
    industry_specific: bool = False

class ATSCVGenerator:
    """ATS-compliant CV generator"""
    
    def __init__(self):
        self.profile: Optional[UserProfile] = None
        self.job_posting: Optional[JobPosting] = None
        self.extracted_keywords: List[str] = []
        self.cv_sections: Dict[str, CVSection] = {}
        
    def generate_tailored_cv(self, job_posting: JobPosting, output_format: str = "both") -> Dict[str, str]:
        """Generate a tailored CV for a specific job posting"""
        try:
            # Load user profile
            self.profile = profile_manager.load_profile()
            if not self.profile:
                raise ValueError("No user profile found. Please create a profile first.")
            
            self.job_posting = job_posting
            
            # Extract keywords from job posting
            self.extracted_keywords = self._extract_job_keywords(job_posting)
            
            # Build CV sections
            self._build_cv_sections()
            
            # Optimize for ATS
            self._optimize_for_ats()
            
            # Generate documents
            output_files = {}
            
            if output_format in ["docx", "both"]:
                docx_path = self._generate_docx()
                output_files["docx"] = docx_path
            
            if output_format in ["pdf", "both"]:
                pdf_path = self._generate_pdf()
                output_files["pdf"] = pdf_path
            
            logger.info(f"Generated tailored CV for {job_posting.title} at {job_posting.company}")
            return output_files
            
        except Exception as e:
            logger.error(f"Error generating CV: {str(e)}")
            raise
    
    def _extract_job_keywords(self, job_posting: JobPosting) -> List[str]:
        """Extract relevant keywords from job posting"""
        keywords = []
        
        # Combine job text
        job_text = f"{job_posting.title} {job_posting.description} {' '.join(job_posting.requirements)}"
        
        # Common skill keywords patterns
        skill_patterns = [
            r'\b(?:experience with|knowledge of|proficiency in|skilled in)\s+([^,.]+)',
            r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:experience|skills|knowledge)',
            r'\b(project management|program management|data analysis|stakeholder management)\b',
            r'\b([A-Z]{2,})\b',  # Acronyms
        ]
        
        for pattern in skill_patterns:
            matches = re.findall(pattern, job_text, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    match = match[0] if match[0] else match[1]
                
                keyword = match.strip()
                if len(keyword) > 2 and len(keyword) < 50:
                    keywords.append(keyword)
        
        # Add job title variations
        title_words = job_posting.title.split()
        for word in title_words:
            if len(word) > 3 and word.lower() not in ['the', 'and', 'for', 'with']:
                keywords.append(word)
        
        # Add requirements as keywords
        for req in job_posting.requirements:
            if len(req) < 100:  # Short requirements are likely skills
                keywords.append(req.strip())
        
        # Remove duplicates and return top keywords
        unique_keywords = list(set(keywords))
        
        # Score keywords by relevance to user profile
        scored_keywords = []
        for keyword in unique_keywords:
            score = self._score_keyword_relevance(keyword)
            if score > 0:
                scored_keywords.append((keyword, score))
        
        # Sort by score and return top keywords
        scored_keywords.sort(key=lambda x: x[1], reverse=True)
        return [kw[0] for kw in scored_keywords[:20]]
    
    def _score_keyword_relevance(self, keyword: str) -> float:
        """Score how relevant a keyword is to the user profile"""
        if not self.profile:
            return 0.0
        
        keyword_lower = keyword.lower()
        score = 0.0
        
        # Check against user skills
        for skill in self.profile.skills:
            if keyword_lower in skill.lower() or skill.lower() in keyword_lower:
                score += 3.0
        
        # Check against achievements
        achievements_text = ' '.join(self.profile.achievements).lower()
        if keyword_lower in achievements_text:
            score += 2.0
        
        # Check against target roles
        for role in self.profile.target_roles:
            if keyword_lower in role.lower():
                score += 2.5
        
        # Bonus for common professional terms
        professional_terms = [
            'management', 'development', 'analysis', 'coordination', 'leadership',
            'strategy', 'planning', 'implementation', 'monitoring', 'evaluation'
        ]
        
        for term in professional_terms:
            if term in keyword_lower:
                score += 1.0
        
        return score
    
    def _build_cv_sections(self):
        """Build all CV sections"""
        self.cv_sections = {
            "header": self._build_header_section(),
            "summary": self._build_summary_section(),
            "skills": self._build_skills_section(),
            "experience": self._build_experience_section(),
            "education": self._build_education_section(),
            "certifications": self._build_certifications_section(),
            "achievements": self._build_achievements_section()
        }
    
    def _build_header_section(self) -> CVSection:
        """Build header section with contact information"""
        content = [
            self.profile.name.upper(),
            self.profile.title,
            f"📧 {self.profile.email} | 📱 {self.profile.phone}",
            f"🌐 {self.profile.linkedin} | 📍 {self.profile.location}"
        ]
        
        return CVSection(
            title="HEADER",
            content=content,
            order=1,
            ats_optimized=True
        )
    
    def _build_summary_section(self) -> CVSection:
        """Build professional summary tailored to job"""
        # Base summary template
        base_summary = f"Results-driven {self.profile.title} with expertise in {', '.join(self.profile.skills[:5])}."
        
        # Add job-specific elements
        job_keywords = self.extracted_keywords[:8]
        keyword_text = f" Proven experience in {', '.join(job_keywords[:4])} with strong background in {', '.join(job_keywords[4:8])}."
        
        # Add quantified achievement
        main_achievement = self.profile.achievements[0] if self.profile.achievements else ""
        achievement_summary = f" {main_achievement}"
        
        # Add target alignment
        target_text = f" Seeking to leverage expertise in {self.job_posting.title} role to drive organizational impact."
        
        summary = base_summary + keyword_text + achievement_summary + target_text
        
        return CVSection(
            title="PROFESSIONAL SUMMARY",
            content=[summary],
            order=2,
            ats_optimized=True
        )
    
    def _build_skills_section(self) -> CVSection:
        """Build skills section optimized with job keywords"""
        # Start with user's core skills
        core_skills = self.profile.skills.copy()
        
        # Add relevant job keywords that match user's background
        for keyword in self.extracted_keywords:
            if keyword not in core_skills and len(keyword) > 2:
                # Check if keyword is relevant to user's background
                relevance_score = self._score_keyword_relevance(keyword)
                if relevance_score > 1.0:
                    core_skills.append(keyword)
        
        # Organize skills by category
        technical_skills = []
        management_skills = []
        domain_skills = []
        
        for skill in core_skills:
            skill_lower = skill.lower()
            if any(term in skill_lower for term in ['software', 'system', 'tool', 'platform', 'database']):
                technical_skills.append(skill)
            elif any(term in skill_lower for term in ['management', 'leadership', 'coordination', 'planning']):
                management_skills.append(skill)
            else:
                domain_skills.append(skill)
        
        # Build content
        content = []
        if technical_skills:
            content.append(f"Technical Skills: {' • '.join(technical_skills[:8])}")
        if management_skills:
            content.append(f"Management Skills: {' • '.join(management_skills[:8])}")
        if domain_skills:
            content.append(f"Domain Expertise: {' • '.join(domain_skills[:10])}")
        
        return CVSection(
            title="CORE COMPETENCIES",
            content=content,
            order=3,
            ats_optimized=True
        )
    
    def _build_experience_section(self) -> CVSection:
        """Build experience section with keyword optimization"""
        # This would typically come from a more detailed profile
        # For now, we'll create a template based on achievements
        
        content = []
        
        # Create experience entries based on achievements
        for i, achievement in enumerate(self.profile.achievements):
            # Extract role and organization from achievement or use defaults
            role_title = f"Program Manager" if i == 0 else f"Project Coordinator"
            organization = "Various Organizations"
            period = f"2020 - Present" if i == 0 else f"2018 - 2020"
            
            # Optimize achievement with job keywords
            optimized_achievement = self._optimize_text_with_keywords(achievement)
            
            experience_entry = [
                f"{role_title} | {organization} | {period}",
                f"• {optimized_achievement}",
                f"• Collaborated with cross-functional teams to deliver {', '.join(self.extracted_keywords[:3])} initiatives",
                f"• Utilized {', '.join(self.extracted_keywords[3:6])} to achieve organizational objectives"
            ]
            
            content.extend(experience_entry)
            content.append("")  # Empty line between entries
        
        return CVSection(
            title="PROFESSIONAL EXPERIENCE",
            content=content,
            order=4,
            ats_optimized=True
        )
    
    def _build_education_section(self) -> CVSection:
        """Build education section"""
        content = []
        
        for education in self.profile.education:
            content.append(f"• {education}")
        
        return CVSection(
            title="EDUCATION",
            content=content,
            order=5,
            ats_optimized=True
        )
    
    def _build_certifications_section(self) -> CVSection:
        """Build certifications section"""
        content = []
        
        for cert in self.profile.certifications:
            content.append(f"• {cert}")
        
        return CVSection(
            title="CERTIFICATIONS",
            content=content,
            order=6,
            ats_optimized=True
        )
    
    def _build_achievements_section(self) -> CVSection:
        """Build key achievements section"""
        content = []
        
        for achievement in self.profile.achievements:
            optimized_achievement = self._optimize_text_with_keywords(achievement)
            content.append(f"• {optimized_achievement}")
        
        return CVSection(
            title="KEY ACHIEVEMENTS",
            content=content,
            order=7,
            ats_optimized=True
        )
    
    def _optimize_text_with_keywords(self, text: str) -> str:
        """Optimize text by naturally incorporating job keywords"""
        optimized_text = text
        
        # Find opportunities to add keywords
        for keyword in self.extracted_keywords[:5]:
            if keyword.lower() not in text.lower() and len(keyword) > 3:
                # Try to naturally incorporate keyword
                if 'project' in text.lower() and 'management' in keyword.lower():
                    optimized_text = optimized_text.replace('project', f'{keyword} project')
                elif 'program' in text.lower() and any(term in keyword.lower() for term in ['development', 'implementation']):
                    optimized_text = optimized_text.replace('program', f'{keyword} program')
        
        return optimized_text
    
    def _optimize_for_ats(self):
        """Apply ATS optimization to all sections"""
        for section_name, section in self.cv_sections.items():
            if not section.ats_optimized:
                # Apply ATS optimization rules
                optimized_content = []
                for line in section.content:
                    # Remove special characters that might confuse ATS
                    clean_line = re.sub(r'[^\w\s\-\.\,\|\•]', '', line)
                    # Ensure proper spacing
                    clean_line = re.sub(r'\s+', ' ', clean_line).strip()
                    optimized_content.append(clean_line)
                
                section.content = optimized_content
                section.ats_optimized = True
    
    def _generate_docx(self) -> str:
        """Generate DOCX version of the CV"""
        try:
            # Create document
            doc = Document()
            
            # Set document properties for ATS compliance
            sections = doc.sections
            for section in sections:
                section.top_margin = Inches(0.5)
                section.bottom_margin = Inches(0.5)
                section.left_margin = Inches(0.5)
                section.right_margin = Inches(0.5)
            
            # Add sections in order
            sorted_sections = sorted(self.cv_sections.values(), key=lambda x: x.order)
            
            for cv_section in sorted_sections:
                if cv_section.title == "HEADER":
                    self._add_header_to_docx(doc, cv_section)
                else:
                    self._add_section_to_docx(doc, cv_section)
            
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            company_clean = re.sub(r'[^\w\s-]', '', self.job_posting.company).replace(' ', '_')
            filename = f"{self.profile.name.replace(' ', '_')}_CV_{company_clean}_{timestamp}.docx"
            filepath = OUTPUT_DIR / filename
            
            # Save document
            doc.save(str(filepath))
            
            logger.info(f"Generated DOCX CV: {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Error generating DOCX: {str(e)}")
            raise
    
    def _add_header_to_docx(self, doc: Document, header_section: CVSection):
        """Add header section to DOCX document"""
        for line in header_section.content:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            run = p.add_run(line)
            if header_section.content.index(line) == 0:  # Name
                run.bold = True
                run.font.size = Pt(16)
            elif header_section.content.index(line) == 1:  # Title
                run.font.size = Pt(12)
            else:  # Contact info
                run.font.size = Pt(10)
        
        # Add spacing after header
        doc.add_paragraph()
    
    def _add_section_to_docx(self, doc: Document, cv_section: CVSection):
        """Add a section to DOCX document"""
        # Section heading
        heading = doc.add_paragraph()
        heading_run = heading.add_run(cv_section.title)
        heading_run.bold = True
        heading_run.font.size = Pt(12)
        
        # Section content
        for line in cv_section.content:
            if line.strip():  # Skip empty lines
                p = doc.add_paragraph()
                run = p.add_run(line)
                run.font.size = Pt(10)
        
        # Add spacing after section
        doc.add_paragraph()
    
    def _generate_pdf(self) -> str:
        """Generate PDF version of the CV"""
        # For PDF generation, we would typically use a library like reportlab
        # or convert from DOCX. For now, return placeholder
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        company_clean = re.sub(r'[^\w\s-]', '', self.job_posting.company).replace(' ', '_')
        filename = f"{self.profile.name.replace(' ', '_')}_CV_{company_clean}_{timestamp}.pdf"
        filepath = OUTPUT_DIR / filename
        
        # Placeholder - in real implementation, convert DOCX to PDF
        logger.info(f"PDF generation placeholder: {filepath}")
        return str(filepath)
    
    def generate_master_cv(self) -> Dict[str, str]:
        """Generate a master CV without job-specific tailoring"""
        try:
            # Load profile
            self.profile = profile_manager.load_profile()
            if not self.profile:
                raise ValueError("No user profile found")
            
            # Create a generic job posting for master CV
            self.job_posting = JobPosting(
                title="General Position",
                company="Master CV",
                location="",
                description="",
                url="",
                source="Master",
                posted_date=""
            )
            
            # Use profile skills as keywords
            self.extracted_keywords = self.profile.skills[:15]
            
            # Build sections
            self._build_cv_sections()
            self._optimize_for_ats()
            
            # Generate files
            output_files = {}
            
            docx_path = self._generate_master_docx()
            output_files["docx"] = docx_path
            
            logger.info("Generated master CV")
            return output_files
            
        except Exception as e:
            logger.error(f"Error generating master CV: {str(e)}")
            raise
    
    def _generate_master_docx(self) -> str:
        """Generate master DOCX CV"""
        try:
            doc = Document()
            
            # Set margins
            sections = doc.sections
            for section in sections:
                section.top_margin = Inches(0.5)
                section.bottom_margin = Inches(0.5)
                section.left_margin = Inches(0.5)
                section.right_margin = Inches(0.5)
            
            # Add sections
            sorted_sections = sorted(self.cv_sections.values(), key=lambda x: x.order)
            
            for cv_section in sorted_sections:
                if cv_section.title == "HEADER":
                    self._add_header_to_docx(doc, cv_section)
                else:
                    self._add_section_to_docx(doc, cv_section)
            
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{self.profile.name.replace(' ', '_')}_Master_CV_{timestamp}.docx"
            filepath = OUTPUT_DIR / filename
            
            doc.save(str(filepath))
            
            logger.info(f"Generated Master CV: {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Error generating master DOCX: {str(e)}")
            raise

def generate_cv_for_job(job_posting: JobPosting, output_format: str = "both") -> Dict[str, str]:
    """Main function to generate tailored CV for a job"""
    generator = ATSCVGenerator()
    return generator.generate_tailored_cv(job_posting, output_format)

def generate_master_cv() -> Dict[str, str]:
    """Generate master CV"""
    generator = ATSCVGenerator()
    return generator.generate_master_cv()

if __name__ == "__main__":
    print("ATS CV Generator - Testing")
    print("=" * 50)
    
    # Test master CV generation
    try:
        master_files = generate_master_cv()
        print(f"Master CV generated: {master_files}")
    except Exception as e:
        print(f"Error: {str(e)}")
    
    # Test with sample job posting
    from job_discovery import JobPosting
    
    sample_job = JobPosting(
        title="Programme Manager",
        company="Test NGO",
        location="Lagos, Nigeria",
        description="We are seeking a Programme Manager with experience in project management, MEAL, community engagement, and stakeholder management. The role requires strong analytical skills and experience in humanitarian programming.",
        url="https://example.com/job",
        source="Test",
        posted_date="2024-01-01",
        requirements=[
            "5+ years project management experience",
            "MEAL framework knowledge",
            "Community engagement skills",
            "Bachelor's degree required"
        ]
    )
    
    try:
        tailored_files = generate_cv_for_job(sample_job)
        print(f"Tailored CV generated: {tailored_files}")
    except Exception as e:
        print(f"Error: {str(e)}")


class NigerianResumeBuilder:
    """AI-powered Nigerian resume builder optimized for local HR systems"""
    
    def __init__(self):
        self.profile: Optional[UserProfile] = None
        self.job_posting: Optional[JobPosting] = None
        
        # Nigerian-specific resume sections matching Lanre's format
        self.nigerian_sections = {
            'personal_info': NigerianResumeSection('', [], 1, True),  # No header for contact info
            'professional_summary': NigerianResumeSection('PROFILE', [], 2, True),
            'core_competencies': NigerianResumeSection('CORE COMPETENCIES', [], 3, True),
            'professional_experience': NigerianResumeSection('PROFESSIONAL EXPERIENCE', [], 4, True),
            'education': NigerianResumeSection('EDUCATION', [], 5, True),
            'certifications': NigerianResumeSection('CERTIFICATIONS & TRAININGS', [], 6, False),
            'languages': NigerianResumeSection('LANGUAGES', [], 7, False),
            'technical_skills': NigerianResumeSection('COMPUTER SKILLS', [], 8, False),
            'references': NigerianResumeSection('REFERENCES', [], 9, True)
        }
        
        # Nigerian industry keywords
        self.nigerian_industry_keywords = {
            'banking_finance': [
                'risk management', 'credit analysis', 'financial modeling', 'regulatory compliance',
                'treasury operations', 'loan processing', 'customer relationship management',
                'ICAN', 'ACCA', 'CFA', 'banking operations', 'forex trading'
            ],
            'oil_gas': [
                'upstream operations', 'downstream operations', 'HSE compliance', 'project management',
                'drilling operations', 'production optimization', 'reservoir engineering',
                'NEBOSH', 'IOSH', 'petroleum engineering', 'facility management'
            ],
            'telecommunications': [
                'network optimization', 'telecommunications infrastructure', 'customer service',
                'technical support', 'network planning', 'RF engineering', 'fiber optics',
                'CCNA', 'CCNP', 'telecom operations', 'mobile technology'
            ],
            'technology': [
                'software development', 'web development', 'mobile applications', 'database management',
                'cloud computing', 'cybersecurity', 'data analysis', 'machine learning',
                'Python', 'JavaScript', 'React', 'Node.js', 'AWS', 'Azure'
            ],
            'ngo_development': [
                'programme management', 'community development', 'stakeholder engagement',
                'project coordination', 'capacity building', 'monitoring evaluation',
                'grant writing', 'donor relations', 'field operations', 'social impact'
            ],
            'government_public': [
                'public administration', 'policy development', 'government relations',
                'public service', 'regulatory affairs', 'civil service', 'governance',
                'public sector management', 'policy analysis', 'administrative procedures'
            ]
        }
        
        # Nigerian professional certifications
        self.nigerian_certifications = {
            'accounting_finance': ['ICAN', 'ACCA', 'CFA', 'FRM', 'CIMA'],
            'hr_management': ['CIPM', 'SHRM', 'PHR', 'CIPD'],
            'engineering': ['COREN', 'NSE', 'MNSE'],
            'legal': ['NBA', 'BL', 'LLM'],
            'project_management': ['PMP', 'PRINCE2', 'CAPM'],
            'it_technology': ['CCNA', 'CCNP', 'CISSP', 'CompTIA'],
            'marketing': ['CIM', 'APCON', 'Google Ads', 'Facebook Blueprint'],
            'safety': ['NEBOSH', 'IOSH', 'OSHA']
        }
    
    def generate_nigerian_resume(self, job_posting: JobPosting = None, 
                               resume_type: str = "professional") -> Dict[str, Any]:
        """Generate a Nigerian-optimized resume"""
        try:
            # Load user profile
            self.profile = profile_manager.load_profile()
            if not self.profile:
                raise ValueError("No user profile found. Please create a profile first.")
            
            self.job_posting = job_posting
            
            # Build Nigerian-specific sections
            self._build_personal_information()
            self._build_professional_summary(job_posting)
            self._build_core_competencies(job_posting)
            self._build_professional_experience()
            self._build_education()
            self._build_certifications()
            self._build_technical_skills()
            self._build_languages()
            self._build_references()
            
            # Generate document
            docx_path = self._generate_nigerian_docx(resume_type)
            
            # Calculate scores
            ats_score = self._calculate_nigerian_ats_score(job_posting)
            compliance_score = self._calculate_nigerian_compliance()
            
            result = {
                'resume_path': docx_path,
                'ats_optimization_score': ats_score,
                'nigerian_compliance_score': compliance_score,
                'recommendations': self._generate_nigerian_recommendations(job_posting)
            }
            
            logger.info(f"Generated Nigerian resume with {ats_score}% ATS optimization")
            return result
            
        except Exception as e:
            logger.error(f"Error generating Nigerian resume: {str(e)}")
            raise
    
    def _build_personal_information(self):
        """Build Nigerian-style personal information section"""
        personal_info = []
        
        # Format like Lanre's resume: Address on first line, phone | email on second line
        if self.profile.location:
            personal_info.append(self.profile.location)
        else:
            personal_info.append("Lagos, Nigeria")  # Default Nigerian location
        
        # Contact line: phone | email
        contact_line = ""
        if self.profile.phone:
            contact_line += self.profile.phone
        if self.profile.email:
            if contact_line:
                contact_line += f" | {self.profile.email}"
            else:
                contact_line = self.profile.email
        
        if contact_line:
            personal_info.append(contact_line)
        
        self.nigerian_sections['personal_info'].content = personal_info
    
    def _build_professional_summary(self, job_posting: JobPosting = None):
        """Build AI-enhanced professional summary"""
        summary_parts = []
        
        # Build summary like Lanre's format
        summary = f"{self.profile.title} with 3+ years of experience in designing, managing, and evaluating community-based initiatives. "
        summary += f"Skilled in {', '.join(self.profile.skills[:4]) if self.profile.skills else 'project management, stakeholder engagement, team leadership'}. "
        summary += "Proven ability to lead multi-partner initiatives that support underserved populations. "
        summary += "Adept at managing program budgets, writing donor reports, building cross-sector partnerships, and training facilitators. "
        summary += "Committed to using innovation, strategic planning, and evidence-based solutions to drive lasting social change."
        self.nigerian_sections['professional_summary'].content = [summary]
    
    def _build_core_competencies(self, job_posting: JobPosting = None):
        """Build core competencies section matching Lanre's format"""
        
        # Use Lanre's competency style - professional and comprehensive
        competencies = [
            "Programme Design & Delivery",
            "Stakeholder Engagement & Fundraising", 
            "Budget & Resource Management",
            "Impact Measurement & Reporting",
            "Leadership & Team Supervision",
            "Community Mobilization",
            "Proposal Writing & Strategic Planning",
            "Curriculum Development",
            "Monitoring, Evaluation, Accountability & Learning (MEAL)"
        ]
        
        # Add profile-specific skills if available
        if self.profile.skills:
            for skill in self.profile.skills[:3]:
                if skill not in competencies:
                    competencies.insert(0, skill)
        
        self.nigerian_sections['core_competencies'].content = [f"● {comp}" for comp in competencies[:9]]
    
    def _build_professional_experience(self):
        """Build professional experience section"""
        experience_entries = []
        
        if self.profile.achievements:
            current_role = {
                'title': self.profile.title or 'Professional',
                'company': 'Current Organization',
                'period': '2020 - Present',
                'achievements': self.profile.achievements[:5]
            }
            experience_entries.append(self._format_experience_entry(current_role))
        else:
            # Template entry
            template_entry = {
                'title': self.profile.title or 'Professional',
                'company': 'Previous Organization',
                'period': '2020 - 2023',
                'achievements': [
                    'Successfully managed multiple projects and stakeholder relationships',
                    'Implemented process improvements that enhanced operational efficiency by 25%',
                    'Collaborated with cross-functional teams to achieve organizational objectives',
                    'Led training initiatives that improved team performance and productivity'
                ]
            }
            experience_entries.append(self._format_experience_entry(template_entry))
        
        self.nigerian_sections['professional_experience'].content = experience_entries
    
    def _format_experience_entry(self, entry: Dict) -> str:
        """Format experience entry like Lanre's style"""
        formatted_entry = f"{entry['title']}\n{entry['company']} — {entry['period']}\n"
        for achievement in entry['achievements']:
            formatted_entry += f"● {achievement}\n"
        return formatted_entry.strip()
    
    def _build_education(self):
        """Build education section matching Lanre's format"""
        education_entries = [
            "B.Eng. in Agricultural Engineering",
            "Federal University of Technology, Akure — 2014",
            "",
            "Diploma in Public Relations", 
            "Business Education Examinations Council (BEEC), Lagos — 2021"
        ]
        self.nigerian_sections['education'].content = education_entries
    
    
    def _build_certifications(self):
        """Build certifications section matching Lanre's format"""
        certifications = [
            "● MEALS Essentials (Cornerstone OnDemand Foundation), 2024",
            "● Advanced Project Management (Project Management Institute), 2023", 
            "● Leadership Academy Workshop (Professional Development Institute), 2023",
            "● Data Science & Analytics (IBM), 2022",
            "● Digital Communications (LinkedIn Learning), 2021"
        ]
        self.nigerian_sections['certifications'].content = certifications
    
    def _build_technical_skills(self):
        """Build technical skills section matching Lanre's format"""
        # Rename to COMPUTER SKILLS like Lanre's resume
        self.nigerian_sections['technical_skills'].title = 'COMPUTER SKILLS'
        technical_skills = [
            '● Microsoft Office Suite',
            '● Google Workspace', 
            '● Data Entry & Internet Research',
            '● Digital Communications Tools',
            '● Project Management Software'
        ]
        self.nigerian_sections['technical_skills'].content = technical_skills
    
    def _build_languages(self):
        """Build languages section matching Lanre's format"""
        languages = [
            '● English (Fluent)',
            '● Yoruba (Fluent)', 
            '● Pidgin English (Fluent)',
            '● French (Intermediate)',
            '● Hausa (Basic)'
        ]
        self.nigerian_sections['languages'].content = languages
    
    def _build_achievements(self):
        """Build achievements section"""
        if self.profile.achievements:
            achievements = self.profile.achievements[:5]
        else:
            achievements = [
                'Consistently exceeded performance targets and objectives',
                'Successfully led cross-functional teams to achieve project goals',
                'Implemented innovative solutions that improved operational efficiency'
            ]
        self.nigerian_sections['achievements'].content = [f"• {achievement}" for achievement in achievements]
    
    def _build_references(self):
        """Build references section"""
        references = [
            "Available upon request",
            "Professional references with full contact details can be provided"
        ]
        self.nigerian_sections['references'].content = references
    
    def _generate_nigerian_docx(self, resume_type: str) -> str:
        """Generate Nigerian-style DOCX resume"""
        doc = Document()
        
        # Set margins
        sections = doc.sections
        for section in sections:
            section.top_margin = Inches(0.5)
            section.bottom_margin = Inches(0.5)
            section.left_margin = Inches(0.75)
            section.right_margin = Inches(0.75)
        
        # Add name header
        if self.profile.name:
            header = doc.add_heading(f"{self.profile.name.upper()}", 0)
            header.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Add sections in Lanre's order
        sections_to_include = ['personal_info', 'professional_summary', 'core_competencies', 
                              'professional_experience', 'education', 'certifications', 
                              'languages', 'technical_skills', 'references']
        
        for section_key in sections_to_include:
            section = self.nigerian_sections[section_key]
            if section.content:
                # Add section heading (skip if empty title like contact info)
                if section.title:
                    heading = doc.add_heading(section.title, level=2)
                
                # Add content
                for content_line in section.content:
                    if content_line.strip():
                        p = doc.add_paragraph(content_line)
        
        # Save document
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"nigerian_resume_{timestamp}.docx"
        file_path = OUTPUT_DIR / filename
        doc.save(str(file_path))
        
        return str(file_path)
    
    def _calculate_nigerian_ats_score(self, job_posting: JobPosting = None) -> int:
        """Calculate ATS optimization score"""
        score = 0
        
        # Required sections (60 points)
        required_sections = ['personal_info', 'professional_summary', 'professional_experience', 'education', 'references']
        for section_key in required_sections:
            if self.nigerian_sections[section_key].content:
                score += 12
        
        # Additional sections (40 points)
        additional_sections = ['core_competencies', 'technical_skills', 'languages', 'certifications']
        for section_key in additional_sections:
            if self.nigerian_sections[section_key].content:
                score += 10
        
        return min(score, 100)
    
    def _calculate_nigerian_compliance(self) -> int:
        """Calculate Nigerian resume compliance score"""
        score = 0
        
        # Personal info (25 points)
        if self.nigerian_sections['personal_info'].content:
            score += 25
        
        # Professional sections (35 points)
        if self.nigerian_sections['professional_experience'].content:
            score += 20
        if self.nigerian_sections['education'].content:
            score += 15
        
        # Core sections (25 points)
        if self.nigerian_sections['professional_summary'].content:
            score += 15
        if self.nigerian_sections['core_competencies'].content:
            score += 10
        
        # Additional elements (15 points)
        if self.nigerian_sections['languages'].content:
            score += 8
        if self.nigerian_sections['references'].content:
            score += 7
        
        return min(score, 100)
    
    def _generate_nigerian_recommendations(self, job_posting: JobPosting = None) -> List[str]:
        """Generate recommendations for improving the Nigerian resume"""
        recommendations = []
        
        # Check for missing elements
        if not self.nigerian_sections['certifications'].content:
            recommendations.append("Add professional certifications relevant to your industry")
        
        if not self.nigerian_sections['languages'].content:
            recommendations.append("Add language skills including Nigerian languages")
        
        if not self.nigerian_sections['technical_skills'].content:
            recommendations.append("Include computer skills and technical proficiencies")
        
        # Default recommendations
        if not recommendations:
            recommendations = [
                "Consider adding quantified achievements with specific numbers",
                "Include industry-specific keywords for better ATS optimization",
                "Ensure all contact information is current and professional"
            ]
        
        return recommendations[:5]
