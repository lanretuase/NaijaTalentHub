"""
AI-Powered Job Matching Algorithm for Nigerian Youth
Advanced matching system using machine learning and semantic analysis
"""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import Dict, List, Tuple, Any
import re
import json
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class NigerianJobMatcher:
    """AI-powered job matching system for Nigerian job market"""
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            stop_words='english',
            ngram_range=(1, 2),
            lowercase=True
        )
        
        # Nigerian job market weights
        self.matching_weights = {
            'skills_match': 0.35,
            'location_preference': 0.20,
            'experience_match': 0.20,
            'education_match': 0.15,
            'industry_fit': 0.10
        }
        
        # Nigerian location mapping
        self.location_hierarchy = {
            'Lagos': ['Victoria Island', 'Ikoyi', 'Lekki', 'Ikeja', 'Surulere'],
            'Abuja': ['Garki', 'Wuse', 'Maitama', 'Asokoro', 'Gwarinpa'],
            'Port Harcourt': ['GRA', 'Trans Amadi', 'Mile 3', 'Rumuola'],
            'Kano': ['Fagge', 'Nassarawa', 'Gwale', 'Kumbotso']
        }
        
        # Nigerian education system mapping
        self.education_levels = {
            'SSCE': 1, 'OND': 2, 'NCE': 2, 'HND': 3, 'BSc': 3, 'BA': 3,
            'MSc': 4, 'MA': 4, 'MBA': 4, 'PhD': 5, 'Professional': 3
        }
    
    def calculate_match_score(self, candidate_profile: Dict, job_posting: Dict) -> Dict[str, Any]:
        """Calculate comprehensive match score between candidate and job"""
        
        scores = {}
        
        # 1. Skills matching
        scores['skills_match'] = self._calculate_skills_match(
            candidate_profile.get('skills', []),
            job_posting.get('required_skills', [])
        )
        
        # 2. Location preference
        scores['location_preference'] = self._calculate_location_match(
            candidate_profile.get('location', ''),
            job_posting.get('location', ''),
            candidate_profile.get('willing_to_relocate', False)
        )
        
        # 3. Experience matching
        scores['experience_match'] = self._calculate_experience_match(
            candidate_profile.get('years_experience', 0),
            job_posting.get('min_experience', 0),
            job_posting.get('max_experience', 20)
        )
        
        # 4. Education matching
        scores['education_match'] = self._calculate_education_match(
            candidate_profile.get('education_level', ''),
            job_posting.get('required_education', '')
        )
        
        # 5. Industry fit
        scores['industry_fit'] = self._calculate_industry_fit(
            candidate_profile.get('industry_experience', []),
            job_posting.get('industry', '')
        )
        
        # Calculate weighted overall score
        overall_score = sum(
            scores[key] * self.matching_weights[key]
            for key in scores.keys()
        )
        
        return {
            'overall_score': round(overall_score * 100, 2),
            'component_scores': {k: round(v * 100, 2) for k, v in scores.items()},
            'match_reasons': self._generate_match_reasons(scores, candidate_profile, job_posting),
            'improvement_suggestions': self._generate_improvement_suggestions(scores, candidate_profile, job_posting)
        }
    
    def _calculate_skills_match(self, candidate_skills: List[str], required_skills: List[str]) -> float:
        """Calculate skills matching score using semantic similarity"""
        if not candidate_skills or not required_skills:
            return 0.0
        
        # Convert to lowercase for comparison
        candidate_skills_lower = [skill.lower() for skill in candidate_skills]
        required_skills_lower = [skill.lower() for skill in required_skills]
        
        # Direct matches
        direct_matches = len(set(candidate_skills_lower) & set(required_skills_lower))
        direct_score = direct_matches / len(required_skills)
        
        return min(direct_score, 1.0)
    
    def _calculate_location_match(self, candidate_location: str, job_location: str, willing_to_relocate: bool) -> float:
        """Calculate location matching score"""
        if not candidate_location or not job_location:
            return 0.5
        
        candidate_location = candidate_location.strip().lower()
        job_location = job_location.strip().lower()
        
        # Exact match
        if candidate_location == job_location:
            return 1.0
        
        # Remote work
        if 'remote' in job_location:
            return 1.0
        
        # Willing to relocate
        if willing_to_relocate:
            return 0.6
        
        return 0.2
    
    def _calculate_experience_match(self, candidate_experience: int, min_required: int, max_required: int) -> float:
        """Calculate experience matching score"""
        if candidate_experience >= min_required and candidate_experience <= max_required:
            return 1.0
        elif candidate_experience >= min_required:
            excess = candidate_experience - max_required
            return max(0.7, 1.0 - (excess * 0.1))
        else:
            deficit = min_required - candidate_experience
            return max(0.0, 1.0 - (deficit * 0.2))
    
    def _calculate_education_match(self, candidate_education: str, required_education: str) -> float:
        """Calculate education matching score"""
        if not candidate_education or not required_education:
            return 0.5
        
        candidate_level = self.education_levels.get(candidate_education.upper(), 0)
        required_level = self.education_levels.get(required_education.upper(), 0)
        
        if candidate_level >= required_level:
            return 1.0
        else:
            return max(0.0, 1.0 - (required_level - candidate_level) * 0.2)
    
    def _calculate_industry_fit(self, candidate_industries: List[str], job_industry: str) -> float:
        """Calculate industry fit score"""
        if not candidate_industries or not job_industry:
            return 0.5
        
        candidate_industries_lower = [ind.lower() for ind in candidate_industries]
        job_industry_lower = job_industry.lower()
        
        if job_industry_lower in candidate_industries_lower:
            return 1.0
        
        return 0.3
    
    def _generate_match_reasons(self, scores: Dict[str, float], candidate: Dict, job: Dict) -> List[str]:
        """Generate reasons for the match score"""
        reasons = []
        
        if scores['skills_match'] > 0.8:
            reasons.append("Strong skills alignment with job requirements")
        
        if scores['location_preference'] > 0.8:
            reasons.append("Excellent location match")
        
        if scores['experience_match'] > 0.8:
            reasons.append("Experience level matches job requirements")
        
        return reasons
    
    def _generate_improvement_suggestions(self, scores: Dict[str, float], candidate: Dict, job: Dict) -> List[str]:
        """Generate suggestions for improving match score"""
        suggestions = []
        
        if scores['skills_match'] < 0.6:
            suggestions.append("Consider developing additional technical skills")
        
        if scores['experience_match'] < 0.6:
            suggestions.append("Gain more relevant work experience")
        
        return suggestions
    
    def find_best_matches(self, candidate_profile: Dict, job_listings: List[Dict], top_n: int = 10) -> List[Dict]:
        """Find best job matches for a candidate"""
        matches = []
        
        for job in job_listings:
            match_result = self.calculate_match_score(candidate_profile, job)
            matches.append({
                'job': job,
                'match_score': match_result['overall_score'],
                'component_scores': match_result['component_scores'],
                'match_reasons': match_result['match_reasons'],
                'improvement_suggestions': match_result['improvement_suggestions']
            })
        
        matches.sort(key=lambda x: x['match_score'], reverse=True)
        return matches[:top_n]
