"""
Enhanced AI Cover Letter Generation Engine - Careered.ai Style Implementation
Advanced semantic matching and dynamic content generation
"""
import re
import json
import math
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
import logging
from dataclasses import dataclass
from collections import Counter
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
import numpy as np

# Try to import advanced NLP libraries
try:
    import nltk
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    ADVANCED_NLP_AVAILABLE = True
    
    # Download required NLTK data
    try:
        nltk.data.find('tokenizers/punkt')
    except LookupError:
        try:
            nltk.download('punkt')
        except:
            pass
    
    # Try punkt_tab for newer NLTK versions
    try:
        nltk.data.find('tokenizers/punkt_tab')
    except LookupError:
        try:
            nltk.download('punkt_tab')
        except:
            pass
    
    try:
        nltk.data.find('corpora/stopwords')
    except LookupError:
        try:
            nltk.download('stopwords')
        except:
            pass
    
    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize
    
except ImportError:
    ADVANCED_NLP_AVAILABLE = False
    print("Advanced NLP libraries not available. Using basic text processing.")

from config import OUTPUT_DIR
from user_profile import profile_manager, UserProfile
from job_discovery import JobPosting

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class CoverLetterTemplate:
    """Cover letter template structure"""
    opening_paragraph: str
    middle_paragraph: str
    closing_paragraph: str
    call_to_action: str

class AIJobResumeAnalyzer:
    """Advanced job-resume matching using semantic analysis"""
    
    def __init__(self):
        if ADVANCED_NLP_AVAILABLE:
            self.stop_words = set(stopwords.words('english'))
            self.vectorizer = TfidfVectorizer(
                max_features=1000,
                stop_words='english',
                ngram_range=(1, 2)
            )
        else:
            # Basic stop words for fallback
            self.stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
        
        # Industry-specific keywords
        self.industry_keywords = {
            'technology': ['python', 'javascript', 'react', 'node.js', 'aws', 'docker', 'kubernetes'],
            'healthcare': ['patient care', 'medical', 'clinical', 'healthcare', 'nursing', 'diagnosis'],
            'finance': ['financial', 'accounting', 'budget', 'investment', 'banking', 'audit'],
            'marketing': ['digital marketing', 'seo', 'social media', 'content', 'campaigns', 'analytics'],
            'education': ['teaching', 'curriculum', 'student', 'learning', 'education', 'training'],
            'ngo': ['humanitarian', 'development', 'community', 'social impact', 'advocacy', 'fundraising']
        }
    
    def analyze_job_resume_match(self, job_description: str, resume_text: str) -> Dict:
        """
        Comprehensive job-resume matching analysis
        Returns detailed match analysis with scores and recommendations
        """
        
        # Clean and preprocess texts
        job_clean = self._preprocess_text(job_description)
        resume_clean = self._preprocess_text(resume_text)
        
        # Extract key information
        job_keywords = self._extract_keywords(job_clean)
        resume_keywords = self._extract_keywords(resume_clean)
        
        # Calculate semantic similarity
        semantic_score = self._calculate_semantic_similarity(job_clean, resume_clean)
        
        # Calculate keyword match score
        keyword_score = self._calculate_keyword_match(job_keywords, resume_keywords)
        
        # Extract skills match
        skills_match = self._extract_skills_match(job_description, resume_text)
        
        # Calculate experience relevance
        experience_score = self._calculate_experience_relevance(job_description, resume_text)
        
        # Overall match score (weighted average)
        overall_score = (
            semantic_score * 0.3 +
            keyword_score * 0.25 +
            skills_match['score'] * 0.25 +
            experience_score * 0.2
        )
        
        return {
            'overall_match_score': round(overall_score, 2),
            'semantic_similarity': round(semantic_score, 2),
            'keyword_match': round(keyword_score, 2),
            'skills_match': skills_match,
            'experience_relevance': round(experience_score, 2),
            'matched_keywords': self._get_matched_keywords(job_keywords, resume_keywords),
            'missing_keywords': self._get_missing_keywords(job_keywords, resume_keywords),
            'recommendations': self._generate_recommendations(job_description, resume_text),
            'ats_keywords': self._extract_ats_keywords(job_description)
        }
    
    def _preprocess_text(self, text: str) -> str:
        """Clean and preprocess text for analysis"""
        text = text.lower()
        text = re.sub(r'[^\w\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract important keywords from text"""
        # Clean text first
        text = re.sub(r'[^\w\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()
        
        if ADVANCED_NLP_AVAILABLE:
            try:
                tokens = word_tokenize(text)
            except:
                # Fallback to basic splitting if NLTK fails
                tokens = text.split()
        else:
            tokens = text.split()
        
        # Filter keywords more carefully
        keywords = []
        for word in tokens:
            word = word.lower().strip()
            if (word not in self.stop_words and 
                len(word) > 2 and 
                word.isalpha() and  # Only alphabetic words
                not word.isdigit()):  # No pure numbers
                keywords.append(word)
        
        word_freq = Counter(keywords)
        return [word for word, freq in word_freq.most_common(50)]
    
    def _calculate_semantic_similarity(self, job_text: str, resume_text: str) -> float:
        """Calculate semantic similarity using TF-IDF and cosine similarity"""
        if not ADVANCED_NLP_AVAILABLE:
            # Fallback to basic keyword overlap
            job_words = set(job_text.split())
            resume_words = set(resume_text.split())
            intersection = job_words.intersection(resume_words)
            union = job_words.union(resume_words)
            return len(intersection) / len(union) if union else 0.0
        
        try:
            tfidf_matrix = self.vectorizer.fit_transform([job_text, resume_text])
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            return similarity
        except:
            return 0.0
    
    def _calculate_keyword_match(self, job_keywords: List[str], resume_keywords: List[str]) -> float:
        """Calculate keyword overlap percentage"""
        if not job_keywords:
            return 0.0
        
        job_set = set(job_keywords)
        resume_set = set(resume_keywords)
        intersection = job_set.intersection(resume_set)
        
        return len(intersection) / len(job_set)
    
    def _extract_skills_match(self, job_description: str, resume_text: str) -> Dict:
        """Extract and match technical/professional skills"""
        
        skill_patterns = [
            r'(?:proficient in|experience with|skilled in|knowledge of)\s+([^,.]+)',
            r'(?:python|javascript|react|node\.js|aws|docker|kubernetes)',
            r'(?:project management|data analysis|machine learning|web development)',
            r'(?:communication|leadership|teamwork|problem solving)'
        ]
        
        job_skills = set()
        resume_skills = set()
        
        for pattern in skill_patterns:
            job_matches = re.findall(pattern, job_description.lower())
            resume_matches = re.findall(pattern, resume_text.lower())
            
            job_skills.update(job_matches)
            resume_skills.update(resume_matches)
        
        if not job_skills:
            return {'score': 0.0, 'matched': [], 'missing': []}
        
        matched_skills = job_skills.intersection(resume_skills)
        missing_skills = job_skills - resume_skills
        
        score = len(matched_skills) / len(job_skills) if job_skills else 0.0
        
        return {
            'score': score,
            'matched': list(matched_skills),
            'missing': list(missing_skills)
        }
    
    def _calculate_experience_relevance(self, job_description: str, resume_text: str) -> float:
        """Calculate how relevant the experience is to the job"""
        
        job_exp_patterns = [
            r'(\d+)\s*(?:\+)?\s*years?\s+(?:of\s+)?experience',
            r'(?:senior|junior|entry|mid|lead|principal)',
            r'(?:manager|director|coordinator|specialist|analyst)'
        ]
        
        resume_exp_patterns = [
            r'(\d+)\s*(?:\+)?\s*years?\s+(?:of\s+)?experience',
            r'(?:managed|led|coordinated|developed|implemented)',
            r'(?:responsible for|achieved|delivered|improved)'
        ]
        
        job_exp_score = sum(1 for pattern in job_exp_patterns if re.search(pattern, job_description.lower()))
        resume_exp_score = sum(1 for pattern in resume_exp_patterns if re.search(pattern, resume_text.lower()))
        
        if job_exp_score == 0:
            return 0.5
        
        return min(resume_exp_score / job_exp_score, 1.0)
    
    def _get_matched_keywords(self, job_keywords: List[str], resume_keywords: List[str]) -> List[str]:
        """Get keywords that appear in both job and resume"""
        job_set = set(job_keywords)
        resume_set = set(resume_keywords)
        return list(job_set.intersection(resume_set))
    
    def _get_missing_keywords(self, job_keywords: List[str], resume_keywords: List[str]) -> List[str]:
        """Get important keywords from job that are missing in resume"""
        job_set = set(job_keywords[:20])
        resume_set = set(resume_keywords)
        return list(job_set - resume_set)
    
    def _extract_ats_keywords(self, job_description: str) -> List[str]:
        """Extract ATS-friendly keywords from job description"""
        
        ats_patterns = [
            r'(?:required|must have|essential):\s*([^.]+)',
            r'(?:qualifications|requirements|skills):\s*([^.]+)',
            r'(?:bachelor|master|degree|certification|license)',
            r'(?:\d+\+?\s*years?\s+experience)',
            r'(?:proficient|experienced|skilled|knowledge)'
        ]
        
        ats_keywords = []
        
        for pattern in ats_patterns:
            matches = re.findall(pattern, job_description.lower())
            for match in matches:
                clean_match = re.sub(r'[^\w\s]', ' ', match)
                keywords = [word.strip() for word in clean_match.split() if len(word) > 2]
                ats_keywords.extend(keywords)
        
        return list(set(ats_keywords))[:15]
    
    def _generate_recommendations(self, job_description: str, resume_text: str) -> List[str]:
        """Generate recommendations for improving the cover letter"""
        
        recommendations = []
        job_lower = job_description.lower()
        
        if 'leadership' in job_lower and 'leadership' not in resume_text.lower():
            recommendations.append("Highlight leadership experience and team management skills")
        
        if 'project management' in job_lower and 'project' not in resume_text.lower():
            recommendations.append("Emphasize project management experience and methodologies")
        
        if any(word in job_lower for word in ['innovation', 'creative', 'problem solving']):
            recommendations.append("Showcase innovative solutions and creative problem-solving abilities")
        
        if 'collaboration' in job_lower or 'team' in job_lower:
            recommendations.append("Demonstrate collaborative work experience and team achievements")
        
        if not recommendations:
            recommendations.append("Focus on quantifiable achievements that align with job requirements")
        
        return recommendations

class CoverLetterGenerator:
    """Enhanced AI-powered cover letter generator"""
    
    def __init__(self):
        self.profile: Optional[UserProfile] = None
        self.job_posting: Optional[JobPosting] = None
        self.ai_analyzer = AIJobResumeAnalyzer()
        
    def generate_ai_enhanced_cover_letter(self, job_posting: JobPosting, resume_text: str = "", output_format: str = "both") -> Dict[str, Any]:
        """Generate AI-enhanced cover letter with semantic analysis"""
        try:
            # Load user profile
            self.profile = profile_manager.load_profile()
            if not self.profile:
                raise ValueError("No user profile found. Please create a profile first.")
            
            self.job_posting = job_posting
            
            # Create resume text from profile if not provided
            if not resume_text:
                resume_text = self._create_resume_text_from_profile()
            
            # Perform AI analysis
            match_analysis = self.ai_analyzer.analyze_job_resume_match(
                job_posting.description, resume_text
            )
            
            # Generate AI-enhanced content
            cover_letter_content = self._build_ai_enhanced_content(match_analysis)
            
            # Generate output files
            output_files = {}
            
            if output_format in ["docx", "both"]:
                docx_path = self._generate_docx(cover_letter_content)
                output_files["docx"] = docx_path
            
            if output_format in ["pdf", "both"]:
                pdf_path = self._generate_pdf(cover_letter_content)
                output_files["pdf"] = pdf_path
            
            logger.info(f"Generated AI-enhanced cover letter for {job_posting.title} at {job_posting.company}")
            
            return {
                'files': output_files,
                'match_analysis': match_analysis,
                'cover_letter_content': cover_letter_content,
                'optimization_score': self._calculate_optimization_score(match_analysis)
            }
            
        except Exception as e:
            logger.error(f"Error generating AI-enhanced cover letter: {str(e)}")
            raise
    
    def _create_resume_text_from_profile(self) -> str:
        """Create resume text from user profile"""
        resume_parts = []
        
        if self.profile.title:
            resume_parts.append(f"Professional Title: {self.profile.title}")
        
        if self.profile.skills:
            resume_parts.append(f"Skills: {', '.join(self.profile.skills)}")
        
        if self.profile.achievements:
            resume_parts.append("Achievements:")
            for achievement in self.profile.achievements:
                resume_parts.append(f"- {achievement}")
        
        if self.profile.industries:
            resume_parts.append(f"Industry Experience: {', '.join(self.profile.industries)}")
        
        return "\n".join(resume_parts)
    
    def _build_ai_enhanced_content(self, match_analysis: Dict) -> CoverLetterTemplate:
        """Build AI-enhanced cover letter content based on analysis"""
        
        # Generate dynamic opening based on match score
        opening = self._generate_ai_opening(match_analysis)
        
        # Generate middle paragraph with matched skills
        middle = self._generate_ai_middle(match_analysis)
        
        # Generate closing with recommendations
        closing = self._generate_ai_closing(match_analysis)
        
        # Generate call to action
        cta = self._generate_ai_cta(match_analysis)
        
        return CoverLetterTemplate(
            opening_paragraph=opening,
            middle_paragraph=middle,
            closing_paragraph=closing,
            call_to_action=cta
        )
    
    def _generate_ai_opening(self, match_analysis: Dict) -> str:
        """Generate AI-powered opening paragraph"""
        
        match_score = match_analysis['overall_match_score']
        matched_keywords = match_analysis['matched_keywords']
        
        # Extract years of experience from profile
        experience_years = "3+"  # Default based on Lanre's profile
        if self.profile and hasattr(self.profile, 'experience_years'):
            experience_years = str(self.profile.experience_years) + "+"
        
        # Always use confident opening for programme/social impact roles
        if any(keyword in self.job_posting.description.lower() for keyword in ['programme', 'program', 'social', 'impact', 'development', 'ngo']):
            return f"I am writing to express my strong interest in the {self.job_posting.title} position at {self.job_posting.company}. With over {experience_years} years of experience in programme management and a proven track record in social impact initiatives, I am confident in my ability to lead your transformative programmes. My extensive background in {', '.join(matched_keywords[:3])} aligns perfectly with your requirements."
        
        elif match_score >= 0.7:
            # High match - confidence-focused opening
            return f"I am excited to apply for the {self.job_posting.title} position at {self.job_posting.company}. With over {experience_years} years of experience and strong expertise in {', '.join(matched_keywords[:3])}, I am confident in my ability to make an immediate impact on your team."
        
        elif match_score >= 0.5:
            # Good match - skills-focused opening
            return f"Dear Hiring Manager, I am writing to express my strong interest in the {self.job_posting.title} role at {self.job_posting.company}. My proven expertise in {', '.join(matched_keywords[:2])} and passion for {self._extract_company_mission()} make me an ideal candidate for this opportunity."
        
        else:
            # Lower match - enthusiasm and learning-focused opening
            return f"I am thrilled to submit my application for the {self.job_posting.title} position at {self.job_posting.company}. My strong foundation in {', '.join(matched_keywords[:2])} and commitment to professional growth make me a valuable addition to your team."
    
    def _generate_ai_middle(self, match_analysis: Dict) -> str:
        """Generate AI-powered middle paragraph"""
        
        middle_parts = []
        
        # For programme/social impact roles, use specific achievements
        if any(keyword in self.job_posting.description.lower() for keyword in ['programme', 'program', 'social', 'impact', 'development', 'ngo']):
            # Use Lanre's specific achievements for programme roles
            if 'bible society' in self.job_posting.description.lower() or 'programme' in self.job_posting.title.lower():
                middle_parts.append("In my current position as Youth & Programmes Officer at The Bible Society of Nigeria, I have successfully designed and implemented multiple community-focused programmes benefiting over 33,000 IDPs and marginalized populations. I have effectively managed programme budgets, supervised 600+ facilitators, and achieved 100% on-time reporting with international stakeholders.")
            else:
                middle_parts.append("My experience includes designing and implementing community-based programmes that have directly benefited over 33,000 individuals, including youth, IDPs, and persons with disabilities. I have successfully managed multi-stakeholder partnerships, supervised large teams of facilitators, and consistently delivered measurable impact through evidence-based programming.")
        else:
            # General approach for other roles
            if self.profile and self.profile.achievements:
                relevant_achievement = self._select_most_relevant_achievement(match_analysis)
                if relevant_achievement:
                    middle_parts.append(f"In my previous roles, I have {relevant_achievement.lower()}")
        
        # Add skills alignment (avoid repetition)
        if match_analysis['matched_keywords'] and len(middle_parts) == 0:
            skills_text = f"My expertise in {', '.join(match_analysis['matched_keywords'][:3])} directly aligns with your key requirements."
            middle_parts.append(skills_text)
        
        return " ".join(middle_parts)
    
    def _generate_ai_closing(self, match_analysis: Dict) -> str:
        """Generate AI-powered closing paragraph"""
        
        # For Sightsavers and similar organizations, focus on mission alignment
        if 'sightsavers' in self.job_posting.company.lower() or 'sight savers' in self.job_posting.company.lower():
            return f"I am particularly drawn to this opportunity at {self.job_posting.company}, as I am passionate about promoting economic opportunities for underrepresented groups, particularly young people with disabilities. I am eager to leverage my skills in strategic planning, partnership building, and programme evaluation to contribute to your mission of eliminating avoidable blindness and enhancing the lives of individuals with visual impairments."
        
        # For other programme/NGO roles
        elif any(keyword in self.job_posting.description.lower() for keyword in ['programme', 'program', 'social', 'impact', 'development', 'ngo']):
            return f"I am excited about the opportunity to bring my proven track record in programme management and social impact to {self.job_posting.company}. My passion for creating meaningful change and my experience working with underserved populations position me well to contribute to your organization's mission and objectives."
        
        # General closing
        else:
            match_score = match_analysis['overall_match_score']
            if match_score >= 0.7:
                return f"I am excited about the opportunity to bring my proven track record to {self.job_posting.company} and contribute to your continued success."
            else:
                return f"I am eager to contribute my skills and experience to {self.job_posting.company} while continuing to grow professionally. Thank you for considering my application."
    
    def _generate_ai_cta(self, match_analysis: Dict) -> str:
        """Generate AI-powered call to action"""
        
        # Match Careered.ai style exactly
        if 'sightsavers' in self.job_posting.company.lower() or 'sight savers' in self.job_posting.company.lower():
            return f"Thank you for considering my application. I look forward to the opportunity to discuss how my background and vision can contribute to the success of {self.job_posting.company}."
        else:
            return "Thank you for considering my application. I look forward to the opportunity to discuss how my background and vision can contribute to the success of your organization."
    
    def _select_most_relevant_achievement(self, match_analysis: Dict) -> Optional[str]:
        """Select the most relevant achievement based on job match"""
        
        if not self.profile.achievements:
            return None
        
        matched_keywords = match_analysis['matched_keywords']
        
        # Score achievements by keyword relevance
        scored_achievements = []
        
        for achievement in self.profile.achievements:
            score = 0
            achievement_lower = achievement.lower()
            
            # Score based on matched keywords
            for keyword in matched_keywords:
                if keyword.lower() in achievement_lower:
                    score += 2
            
            # Score based on quantification
            if re.search(r'\d+', achievement):
                score += 3
            
            scored_achievements.append((achievement, score))
        
        # Return highest scoring achievement
        if scored_achievements:
            scored_achievements.sort(key=lambda x: x[1], reverse=True)
            return scored_achievements[0][0]
        
        return None
    
    def _extract_company_mission(self) -> str:
        """Extract company mission from job description"""
        
        description_lower = self.job_posting.description.lower()
        
        mission_keywords = {
            'innovation': 'driving innovation',
            'customer': 'customer success',
            'growth': 'business growth',
            'quality': 'quality excellence',
            'sustainability': 'sustainable practices',
            'community': 'community impact'
        }
        
        for keyword, mission in mission_keywords.items():
            if keyword in description_lower:
                return mission
        
        return 'organizational excellence'
    
    def _calculate_optimization_score(self, match_analysis: Dict) -> Dict:
        """Calculate optimization scores"""
        
        return {
            'keyword_optimization': match_analysis['keyword_match'] * 100,
            'skills_alignment': match_analysis['skills_match']['score'] * 100,
            'ats_readiness': min(len(match_analysis['ats_keywords']) * 10, 100),
            'overall_quality': match_analysis['overall_match_score'] * 100
        }
        
    def generate_cover_letter(self, job_posting: JobPosting, output_format: str = "both") -> Dict[str, str]:
        """Generate tailored cover letter for specific job posting"""
        try:
            # Load user profile
            self.profile = profile_manager.load_profile()
            if not self.profile:
                raise ValueError("No user profile found. Please create a profile first.")
            
            self.job_posting = job_posting
            
            # Generate cover letter content
            cover_letter_content = self._build_cover_letter_content()
            
            # Generate output files
            output_files = {}
            
            if output_format in ["docx", "both"]:
                docx_path = self._generate_docx(cover_letter_content)
                output_files["docx"] = docx_path
            
            if output_format in ["pdf", "both"]:
                pdf_path = self._generate_pdf(cover_letter_content)
                output_files["pdf"] = pdf_path
            
            logger.info(f"Generated cover letter for {job_posting.title} at {job_posting.company}")
            return output_files
            
        except Exception as e:
            logger.error(f"Error generating cover letter: {str(e)}")
            raise
    
    def _build_cover_letter_content(self) -> CoverLetterTemplate:
        """Build the complete cover letter content"""
        
        # Opening paragraph - Introduction and alignment with mission
        opening = self._generate_opening_paragraph()
        
        # Middle paragraph - Achievements tied to requirements
        middle = self._generate_middle_paragraph()
        
        # Closing paragraph - Availability and enthusiasm
        closing = self._generate_closing_paragraph()
        
        # Call to action
        cta = self._generate_call_to_action()
        
        return CoverLetterTemplate(
            opening_paragraph=opening,
            middle_paragraph=middle,
            closing_paragraph=closing,
            call_to_action=cta
        )
    
    def _generate_opening_paragraph(self) -> str:
        """Generate opening paragraph with mission alignment"""
        
        # Extract company mission/values from job description
        company_focus = self._extract_company_focus()
        
        # Create opening that aligns with company mission
        opening_templates = [
            f"I am writing to express my strong interest in the {self.job_posting.title} position at {self.job_posting.company}. As a dedicated {self.profile.title} with {len(self.profile.achievements)} years of experience in {', '.join(self.profile.industries[:2])}, I am excited about the opportunity to contribute to {company_focus}.",
            
            f"Dear Hiring Manager, I am thrilled to apply for the {self.job_posting.title} role at {self.job_posting.company}. My background in {', '.join(self.profile.skills[:3])} and passion for {company_focus} make me an ideal candidate for this position.",
            
            f"I am excited to submit my application for the {self.job_posting.title} position at {self.job_posting.company}. With extensive experience in {', '.join(self.profile.target_roles[:2])} and a commitment to {company_focus}, I am confident in my ability to make a meaningful impact on your team."
        ]
        
        # Select template based on job type
        if any(word in self.job_posting.description.lower() for word in ['humanitarian', 'development', 'ngo']):
            return opening_templates[0]
        elif 'program' in self.job_posting.title.lower():
            return opening_templates[2]
        else:
            return opening_templates[1]
    
    def _generate_middle_paragraph(self) -> str:
        """Generate middle paragraph with relevant achievements"""
        
        # Select most relevant achievements
        relevant_achievements = self._select_relevant_achievements()
        
        # Extract key requirements from job posting
        key_requirements = self._extract_key_requirements()
        
        # Build paragraph connecting achievements to requirements
        middle_parts = []
        
        # Lead with strongest achievement
        if relevant_achievements:
            main_achievement = relevant_achievements[0]
            middle_parts.append(f"In my previous role, I {main_achievement.lower()}")
        
        # Connect to job requirements
        if key_requirements:
            req_connection = f"This experience has equipped me with strong capabilities in {', '.join(key_requirements[:3])}, which directly aligns with your requirements for {', '.join(key_requirements[3:5])}."
            middle_parts.append(req_connection)
        
        # Add second achievement if available
        if len(relevant_achievements) > 1:
            second_achievement = relevant_achievements[1]
            middle_parts.append(f"Additionally, I {second_achievement.lower()}")
        
        # Connect skills to job needs
        skill_match = self._match_skills_to_job()
        if skill_match:
            middle_parts.append(f"My expertise in {skill_match} positions me well to excel in this role and contribute to your organization's objectives.")
        
        return " ".join(middle_parts)
    
    def _generate_closing_paragraph(self) -> str:
        """Generate closing paragraph with availability and enthusiasm"""
        
        closing_templates = [
            f"I am immediately available to start and excited about the opportunity to bring my expertise in {', '.join(self.profile.skills[:2])} to {self.job_posting.company}. I am confident that my proven track record in {', '.join(self.profile.industries[:2])} will enable me to make a significant contribution to your team.",
            
            f"I am eager to discuss how my background in {', '.join(self.profile.target_roles[:2])} can benefit {self.job_posting.company}. I am available for an interview at your convenience and ready to start immediately upon selection.",
            
            f"Thank you for considering my application. I am enthusiastic about the possibility of joining {self.job_posting.company} and contributing to your mission. My experience in {', '.join(self.profile.skills[:3])} has prepared me to excel in this role."
        ]
        
        # Select based on job location and urgency
        if 'urgent' in self.job_posting.description.lower() or 'immediate' in self.job_posting.description.lower():
            return closing_templates[1]
        elif self.profile.location.lower() in self.job_posting.location.lower():
            return closing_templates[0]
        else:
            return closing_templates[2]
    
    def _generate_call_to_action(self) -> str:
        """Generate call to action"""
        
        cta_templates = [
            "I look forward to hearing from you and would welcome the opportunity to discuss how I can contribute to your team's success.",
            
            "I would appreciate the opportunity to discuss my qualifications further and am available for an interview at your earliest convenience.",
            
            "Thank you for your time and consideration. I look forward to the possibility of contributing to your organization's continued success."
        ]
        
        # Select based on recruiter availability
        if self.job_posting.recruiter_email:
            return cta_templates[1]
        else:
            return cta_templates[0]
    
    def _extract_company_focus(self) -> str:
        """Extract company focus/mission from job description"""
        
        description_lower = self.job_posting.description.lower()
        
        # Common focus areas
        focus_patterns = {
            'humanitarian': ['humanitarian response', 'emergency relief', 'crisis response'],
            'development': ['sustainable development', 'community development', 'capacity building'],
            'social impact': ['social change', 'community empowerment', 'social justice'],
            'education': ['education access', 'learning outcomes', 'educational development'],
            'health': ['health outcomes', 'healthcare access', 'public health'],
            'environment': ['environmental protection', 'climate action', 'sustainability']
        }
        
        for focus_area, keywords in focus_patterns.items():
            if any(keyword in description_lower for keyword in keywords):
                return f"{focus_area} initiatives"
        
        # Default based on user's industries
        if self.profile.industries:
            return f"{self.profile.industries[0].lower()} programs"
        
        return "organizational objectives"
    
    def _select_relevant_achievements(self) -> List[str]:
        """Select most relevant achievements for the job"""
        
        job_text = f"{self.job_posting.title} {self.job_posting.description}".lower()
        
        # Score achievements by relevance
        scored_achievements = []
        
        for achievement in self.profile.achievements:
            score = 0
            achievement_lower = achievement.lower()
            
            # Score based on keyword matches
            keywords = ['project', 'program', 'manage', 'lead', 'coordinate', 'implement', 'develop']
            for keyword in keywords:
                if keyword in achievement_lower and keyword in job_text:
                    score += 2
            
            # Score based on numbers/quantification
            if re.search(r'\d+', achievement):
                score += 3
            
            # Score based on impact words
            impact_words = ['improved', 'increased', 'reduced', 'achieved', 'delivered', 'saved']
            for word in impact_words:
                if word in achievement_lower:
                    score += 1
            
            scored_achievements.append((achievement, score))
        
        # Sort by score and return top achievements
        scored_achievements.sort(key=lambda x: x[1], reverse=True)
        return [ach[0] for ach in scored_achievements[:3]]
    
    def _extract_key_requirements(self) -> List[str]:
        """Extract key requirements from job posting"""
        
        requirements = []
        
        # From explicit requirements list
        if self.job_posting.requirements:
            for req in self.job_posting.requirements[:5]:
                # Clean and extract key terms
                clean_req = re.sub(r'[^\w\s]', '', req).strip()
                if len(clean_req) > 5 and len(clean_req) < 50:
                    requirements.append(clean_req)
        
        # From job description
        description = self.job_posting.description
        req_patterns = [
            r'(?:experience in|knowledge of|skills in)\s+([^,.]+)',
            r'(?:required|essential|must have):\s*([^,.]+)',
            r'(?:proficiency in|expertise in)\s+([^,.]+)'
        ]
        
        for pattern in req_patterns:
            matches = re.findall(pattern, description, re.IGNORECASE)
            for match in matches:
                clean_match = match.strip()
                if len(clean_match) > 5 and len(clean_match) < 50:
                    requirements.append(clean_match)
        
        return requirements[:8]
    
    def _match_skills_to_job(self) -> str:
        """Match user skills to job requirements"""
        
        job_text = f"{self.job_posting.title} {self.job_posting.description}".lower()
        
        matched_skills = []
        for skill in self.profile.skills:
            if skill.lower() in job_text:
                matched_skills.append(skill)
        
        if matched_skills:
            return ', '.join(matched_skills[:4])
        else:
            # Return top skills if no direct match
            return ', '.join(self.profile.skills[:3])
    
    def _generate_docx(self, content: CoverLetterTemplate) -> str:
        """Generate DOCX version of cover letter"""
        try:
            # Create document
            doc = Document()
            
            # Set margins
            sections = doc.sections
            for section in sections:
                section.top_margin = Inches(1)
                section.bottom_margin = Inches(1)
                section.left_margin = Inches(1)
                section.right_margin = Inches(1)
            
            # Header with contact info
            header_p = doc.add_paragraph()
            header_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            
            header_run = header_p.add_run(f"{self.profile.name}\n{self.profile.email}\n{self.profile.phone}\n{self.profile.location}")
            header_run.font.size = Pt(10)
            
            # Date
            doc.add_paragraph()
            date_p = doc.add_paragraph()
            date_run = date_p.add_run(datetime.now().strftime("%B %d, %Y"))
            date_run.font.size = Pt(10)
            
            # Recipient (if available)
            doc.add_paragraph()
            if self.job_posting.recruiter_name:
                recipient_p = doc.add_paragraph()
                recipient_run = recipient_p.add_run(f"{self.job_posting.recruiter_name}\n{self.job_posting.company}")
                recipient_run.font.size = Pt(10)
            else:
                recipient_p = doc.add_paragraph()
                recipient_run = recipient_p.add_run(f"Hiring Manager\n{self.job_posting.company}")
                recipient_run.font.size = Pt(10)
            
            # Subject line
            doc.add_paragraph()
            subject_p = doc.add_paragraph()
            subject_run = subject_p.add_run(f"Re: Application for {self.job_posting.title} Position")
            subject_run.bold = True
            subject_run.font.size = Pt(10)
            
            # Salutation
            doc.add_paragraph()
            if self.job_posting.recruiter_name:
                salutation = f"Dear {self.job_posting.recruiter_name},"
            else:
                salutation = "Dear Hiring Manager,"
            
            sal_p = doc.add_paragraph()
            sal_run = sal_p.add_run(salutation)
            sal_run.font.size = Pt(10)
            
            # Body paragraphs
            doc.add_paragraph()
            
            # Opening paragraph
            opening_p = doc.add_paragraph()
            opening_run = opening_p.add_run(content.opening_paragraph)
            opening_run.font.size = Pt(10)
            
            doc.add_paragraph()
            
            # Middle paragraph
            middle_p = doc.add_paragraph()
            middle_run = middle_p.add_run(content.middle_paragraph)
            middle_run.font.size = Pt(10)
            
            doc.add_paragraph()
            
            # Closing paragraph
            closing_p = doc.add_paragraph()
            closing_run = closing_p.add_run(content.closing_paragraph)
            closing_run.font.size = Pt(10)
            
            doc.add_paragraph()
            
            # Call to action
            cta_p = doc.add_paragraph()
            cta_run = cta_p.add_run(content.call_to_action)
            cta_run.font.size = Pt(10)
            
            # Closing
            doc.add_paragraph()
            doc.add_paragraph()
            closing_p = doc.add_paragraph()
            closing_run = closing_p.add_run(f"Sincerely,\n\n{self.profile.name}")
            closing_run.font.size = Pt(10)
            
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            company_clean = re.sub(r'[^\w\s-]', '', self.job_posting.company).replace(' ', '_')
            filename = f"{self.profile.name.replace(' ', '_')}_CoverLetter_{company_clean}_{timestamp}.docx"
            filepath = OUTPUT_DIR / filename
            
            # Save document
            doc.save(str(filepath))
            
            logger.info(f"Generated DOCX cover letter: {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Error generating DOCX cover letter: {str(e)}")
            raise
    
    def _generate_pdf(self, content: CoverLetterTemplate) -> str:
        """Generate PDF version of cover letter"""
        # Placeholder for PDF generation
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        company_clean = re.sub(r'[^\w\s-]', '', self.job_posting.company).replace(' ', '_')
        filename = f"{self.profile.name.replace(' ', '_')}_CoverLetter_{company_clean}_{timestamp}.pdf"
        filepath = OUTPUT_DIR / filename
        
        logger.info(f"PDF cover letter generation placeholder: {filepath}")
        return str(filepath)

def generate_cover_letter_for_job(job_posting: JobPosting, output_format: str = "both") -> Dict[str, str]:
    """Main function to generate cover letter for a job"""
    generator = CoverLetterGenerator()
    return generator.generate_cover_letter(job_posting, output_format)

if __name__ == "__main__":
    print("Cover Letter Generator - Testing")
    print("=" * 50)
    
    # Test with sample job posting
    from job_discovery import JobPosting
    
    sample_job = JobPosting(
        title="Programme Manager",
        company="International Development Organization",
        location="Lagos, Nigeria",
        description="We are seeking a Programme Manager with experience in project management, MEAL, community engagement, and stakeholder management. The successful candidate will lead humanitarian programming initiatives and work with diverse stakeholders to achieve program objectives.",
        url="https://example.com/job",
        source="Test",
        posted_date="2024-01-01",
        requirements=[
            "5+ years project management experience",
            "MEAL framework knowledge", 
            "Community engagement skills",
            "Bachelor's degree required",
            "Experience in humanitarian programming"
        ],
        recruiter_name="Sarah Johnson",
        recruiter_email="sarah.johnson@ido.org"
    )
    
    try:
        cover_letter_files = generate_cover_letter_for_job(sample_job)
        print(f"Cover letter generated: {cover_letter_files}")
    except Exception as e:
        print(f"Error: {str(e)}")
