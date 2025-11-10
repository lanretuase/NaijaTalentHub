"""
Comprehensive CV Generator for NaijaTalentHub
Creates world-class, ATS-compliant CVs following Nigerian professional standards
Based on Lanre Joshua Oguntuase's top-tier resume format
"""

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.shared import OxmlElement, qn
from docx.oxml.ns import qn as qn_func
from datetime import datetime
from typing import Dict, List, Optional
import os


class ComprehensiveCVGenerator:
    """Generate comprehensive, professional CVs for Nigerian job market"""
    
    def __init__(self):
        self.document = None
        self.output_dir = "Generated_Applications"
        os.makedirs(self.output_dir, exist_ok=True)
        
    def create_cv(self, cv_data: Dict) -> str:
        """
        Create a comprehensive CV document
        
        Args:
            cv_data: Dictionary containing all CV information
            
        Returns:
            Path to generated CV file
        """
        self.document = Document()
        
        # Set document margins (narrow margins for more content)
        sections = self.document.sections
        for section in sections:
            section.top_margin = Inches(0.5)
            section.bottom_margin = Inches(0.5)
            section.left_margin = Inches(0.75)
            section.right_margin = Inches(0.75)
        
        # Build CV sections
        self._add_header(cv_data.get('personal_info', {}))
        self._add_profile_summary(cv_data.get('profile_summary', ''))
        self._add_core_competencies(cv_data.get('core_competencies', []))
        self._add_professional_experience(cv_data.get('experience', []))
        self._add_education(cv_data.get('education', []))
        self._add_certifications(cv_data.get('certifications', []))
        self._add_technical_skills(cv_data.get('technical_skills', {}))
        self._add_achievements(cv_data.get('achievements', []))
        self._add_professional_affiliations(cv_data.get('affiliations', []))
        self._add_additional_information(cv_data.get('additional_info', {}))
        
        # Save document
        filename = self._generate_filename(cv_data.get('personal_info', {}).get('full_name', 'CV'))
        filepath = os.path.join(self.output_dir, filename)
        self.document.save(filepath)
        
        return filepath
    
    def _add_header(self, personal_info: Dict):
        """Add professional header with contact information"""
        # Name
        name_para = self.document.add_paragraph()
        name_run = name_para.add_run(personal_info.get('full_name', '').upper())
        name_run.font.size = Pt(18)
        name_run.font.bold = True
        name_run.font.color.rgb = RGBColor(0, 51, 102)  # Dark blue
        name_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Professional Title
        if personal_info.get('professional_title'):
            title_para = self.document.add_paragraph()
            title_run = title_para.add_run(personal_info['professional_title'])
            title_run.font.size = Pt(12)
            title_run.font.bold = True
            title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Contact Information (single line format)
        contact_parts = []
        
        if personal_info.get('address'):
            contact_parts.append(personal_info['address'])
        
        if personal_info.get('phone'):
            contact_parts.append(f"📱 {personal_info['phone']}")
        
        if personal_info.get('email'):
            contact_parts.append(f"✉ {personal_info['email']}")
        
        if personal_info.get('linkedin'):
            contact_parts.append(f"🔗 {personal_info['linkedin']}")
        
        if contact_parts:
            contact_para = self.document.add_paragraph()
            contact_run = contact_para.add_run(' | '.join(contact_parts))
            contact_run.font.size = Pt(10)
            contact_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Add spacing
        self.document.add_paragraph()
    
    def _add_section_heading(self, title: str):
        """Add a section heading with formatting"""
        heading_para = self.document.add_paragraph()
        heading_run = heading_para.add_run(title.upper())
        heading_run.font.size = Pt(12)
        heading_run.font.bold = True
        heading_run.font.color.rgb = RGBColor(0, 51, 102)
        
        # Add bottom border
        pPr = heading_para._element.get_or_add_pPr()
        pBdr = OxmlElement('w:pBdr')
        bottom = OxmlElement('w:bottom')
        bottom.set(qn('w:val'), 'single')
        bottom.set(qn('w:sz'), '6')
        bottom.set(qn('w:space'), '1')
        bottom.set(qn('w:color'), '003366')
        pBdr.append(bottom)
        pPr.append(pBdr)
        
        self.document.add_paragraph()  # Spacing
    
    def _add_profile_summary(self, summary: str):
        """Add professional profile/summary section"""
        if not summary:
            return
        
        self._add_section_heading('PROFILE')
        
        para = self.document.add_paragraph(summary)
        para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        para_format = para.paragraph_format
        para_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        
        self.document.add_paragraph()  # Spacing
    
    def _add_core_competencies(self, competencies: List[str]):
        """Add core competencies section with bullet points"""
        if not competencies:
            return
        
        self._add_section_heading('CORE COMPETENCIES')
        
        # Create 3-column layout
        table = self.document.add_table(rows=1, cols=3)
        table.autofit = False
        table.allow_autofit = False
        
        for i, competency in enumerate(competencies):
            row_idx = i // 3
            col_idx = i % 3
            
            # Add new row if needed
            if col_idx == 0 and i > 0:
                table.add_row()
            
            cell = table.rows[row_idx].cells[col_idx]
            para = cell.paragraphs[0]
            run = para.add_run(f"● {competency}")
            run.font.size = Pt(10)
        
        self.document.add_paragraph()  # Spacing
    
    def _add_professional_experience(self, experiences: List[Dict]):
        """Add professional experience section"""
        if not experiences:
            return
        
        self._add_section_heading('PROFESSIONAL EXPERIENCE')
        
        for exp in experiences:
            # Job Title and Company
            title_para = self.document.add_paragraph()
            title_run = title_para.add_run(exp.get('job_title', ''))
            title_run.font.bold = True
            title_run.font.size = Pt(11)
            
            # Company and Duration
            company_para = self.document.add_paragraph()
            company_text = f"{exp.get('company', '')} — {exp.get('start_date', '')} to {exp.get('end_date', 'Present')}"
            if exp.get('location'):
                company_text += f" | {exp['location']}"
            company_run = company_para.add_run(company_text)
            company_run.font.size = Pt(10)
            company_run.font.italic = True
            
            # Responsibilities and Achievements
            for responsibility in exp.get('responsibilities', []):
                bullet_para = self.document.add_paragraph(style='List Bullet')
                bullet_para.add_run(responsibility).font.size = Pt(10)
                bullet_para.paragraph_format.left_indent = Inches(0.25)
            
            self.document.add_paragraph()  # Spacing between jobs
    
    def _add_education(self, education_list: List[Dict]):
        """Add education section"""
        if not education_list:
            return
        
        self._add_section_heading('EDUCATION')
        
        for edu in education_list:
            # Degree and Institution
            degree_para = self.document.add_paragraph()
            degree_run = degree_para.add_run(edu.get('degree', ''))
            degree_run.font.bold = True
            degree_run.font.size = Pt(11)
            
            # Institution and Year
            inst_para = self.document.add_paragraph()
            inst_text = f"{edu.get('institution', '')} — {edu.get('graduation_year', '')}"
            if edu.get('grade'):
                inst_text += f" | {edu['grade']}"
            inst_run = inst_para.add_run(inst_text)
            inst_run.font.size = Pt(10)
            inst_run.font.italic = True
            
            # Additional details
            if edu.get('details'):
                for detail in edu['details']:
                    detail_para = self.document.add_paragraph(style='List Bullet')
                    detail_para.add_run(detail).font.size = Pt(10)
                    detail_para.paragraph_format.left_indent = Inches(0.25)
            
            self.document.add_paragraph()  # Spacing
    
    def _add_certifications(self, certifications: List[Dict]):
        """Add certifications and training section"""
        if not certifications:
            return
        
        self._add_section_heading('CERTIFICATIONS & TRAININGS')
        
        for cert in certifications:
            cert_para = self.document.add_paragraph(style='List Bullet')
            cert_text = cert.get('name', '')
            
            if cert.get('issuing_organization'):
                cert_text += f" — {cert['issuing_organization']}"
            
            if cert.get('year'):
                cert_text += f" ({cert['year']})"
            
            cert_run = cert_para.add_run(cert_text)
            cert_run.font.size = Pt(10)
            cert_para.paragraph_format.left_indent = Inches(0.25)
        
        self.document.add_paragraph()  # Spacing
    
    def _add_technical_skills(self, skills: Dict):
        """Add technical/computer skills section"""
        if not skills:
            return
        
        self._add_section_heading('TECHNICAL SKILLS')
        
        for category, skill_list in skills.items():
            if skill_list:
                skill_para = self.document.add_paragraph()
                category_run = skill_para.add_run(f"{category}: ")
                category_run.font.bold = True
                category_run.font.size = Pt(10)
                
                skills_run = skill_para.add_run(', '.join(skill_list))
                skills_run.font.size = Pt(10)
        
        self.document.add_paragraph()  # Spacing
    
    def _add_achievements(self, achievements: List[str]):
        """Add key achievements section"""
        if not achievements:
            return
        
        self._add_section_heading('KEY ACHIEVEMENTS')
        
        for achievement in achievements:
            achieve_para = self.document.add_paragraph(style='List Bullet')
            achieve_para.add_run(achievement).font.size = Pt(10)
            achieve_para.paragraph_format.left_indent = Inches(0.25)
        
        self.document.add_paragraph()  # Spacing
    
    def _add_professional_affiliations(self, affiliations: List[Dict]):
        """Add professional memberships and affiliations"""
        if not affiliations:
            return
        
        self._add_section_heading('PROFESSIONAL AFFILIATIONS')
        
        for affiliation in affiliations:
            aff_para = self.document.add_paragraph(style='List Bullet')
            aff_text = affiliation.get('organization', '')
            
            if affiliation.get('role'):
                aff_text += f" — {affiliation['role']}"
            
            if affiliation.get('year'):
                aff_text += f" ({affiliation['year']})"
            
            aff_para.add_run(aff_text).font.size = Pt(10)
            aff_para.paragraph_format.left_indent = Inches(0.25)
        
        self.document.add_paragraph()  # Spacing
    
    def _add_additional_information(self, additional_info: Dict):
        """Add additional information section"""
        if not additional_info:
            return
        
        self._add_section_heading('ADDITIONAL INFORMATION')
        
        info_items = []
        
        if additional_info.get('nysc_status'):
            info_items.append(f"NYSC Status: {additional_info['nysc_status']}")
        
        if additional_info.get('state_of_origin'):
            info_items.append(f"State of Origin: {additional_info['state_of_origin']}")
        
        if additional_info.get('languages'):
            info_items.append(f"Languages: {additional_info['languages']}")
        
        if additional_info.get('nationality'):
            info_items.append(f"Nationality: {additional_info['nationality']}")
        
        if additional_info.get('marital_status'):
            info_items.append(f"Marital Status: {additional_info['marital_status']}")
        
        if additional_info.get('date_of_birth'):
            info_items.append(f"Date of Birth: {additional_info['date_of_birth']}")
        
        if additional_info.get('references'):
            info_items.append(f"References: {additional_info['references']}")
        
        for item in info_items:
            para = self.document.add_paragraph(style='List Bullet')
            para.add_run(item).font.size = Pt(10)
            para.paragraph_format.left_indent = Inches(0.25)
        
        self.document.add_paragraph()  # Spacing
    
    def _generate_filename(self, name: str) -> str:
        """Generate filename for CV"""
        # Clean name
        clean_name = ''.join(c for c in name if c.isalnum() or c in (' ', '_')).strip()
        clean_name = clean_name.replace(' ', '_')
        
        # Add timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        return f"{clean_name}_Comprehensive_CV_{timestamp}.docx"


def generate_comprehensive_cv(cv_data: Dict) -> str:
    """
    Convenience function to generate a comprehensive CV
    
    Args:
        cv_data: Dictionary containing all CV information
        
    Returns:
        Path to generated CV file
    """
    generator = ComprehensiveCVGenerator()
    return generator.create_cv(cv_data)


# Example usage and data structure
if __name__ == "__main__":
    sample_cv_data = {
        'personal_info': {
            'full_name': 'John Doe',
            'professional_title': 'Senior Program Manager',
            'address': '123 Lagos Street, Victoria Island, Lagos',
            'phone': '+234 801 234 5678',
            'email': 'john.doe@email.com',
            'linkedin': 'linkedin.com/in/johndoe'
        },
        'profile_summary': 'Results-driven Senior Program Manager with 8+ years of experience in managing complex development projects across West Africa. Proven track record of delivering $10M+ programs on time and within budget. Expert in stakeholder management, monitoring & evaluation, and capacity building. Strong background in humanitarian response, health systems strengthening, and community development.',
        'core_competencies': [
            'Program Management',
            'Strategic Planning',
            'Stakeholder Engagement',
            'Budget Management',
            'Monitoring & Evaluation',
            'Team Leadership',
            'Grant Management',
            'Risk Management',
            'Capacity Building'
        ],
        'experience': [
            {
                'job_title': 'Senior Program Manager',
                'company': 'International Development Organization',
                'location': 'Lagos, Nigeria',
                'start_date': 'January 2020',
                'end_date': 'Present',
                'responsibilities': [
                    'Led implementation of $5M health systems strengthening program across 6 Nigerian states, achieving 95% target completion',
                    'Managed team of 15 staff members and coordinated with 20+ implementing partners',
                    'Developed and implemented M&E framework resulting in 30% improvement in program outcomes',
                    'Secured $2M additional funding through successful grant proposal development'
                ]
            }
        ],
        'education': [
            {
                'degree': 'Master of Public Health (MPH)',
                'institution': 'University of Lagos',
                'graduation_year': '2016',
                'grade': 'Distinction'
            }
        ],
        'certifications': [
            {
                'name': 'Project Management Professional (PMP)',
                'issuing_organization': 'PMI',
                'year': '2019'
            }
        ],
        'technical_skills': {
            'Software': ['MS Office Suite', 'SPSS', 'Tableau', 'Salesforce'],
            'Project Management': ['MS Project', 'Asana', 'Trello', 'Monday.com']
        },
        'achievements': [
            'Successfully managed 10+ development projects with combined budget of $15M',
            'Increased program efficiency by 40% through implementation of digital monitoring systems',
            'Trained 500+ community health workers across Nigeria'
        ],
        'affiliations': [
            {
                'organization': 'Project Management Institute (PMI)',
                'role': 'Member',
                'year': '2018-Present'
            }
        ],
        'additional_info': {
            'nysc_status': 'Completed',
            'state_of_origin': 'Lagos State',
            'languages': 'English (Native), Yoruba (Fluent), French (Intermediate)',
            'nationality': 'Nigerian',
            'references': 'Available upon request'
        }
    }
    
    filepath = generate_comprehensive_cv(sample_cv_data)
    print(f"CV generated successfully: {filepath}")
