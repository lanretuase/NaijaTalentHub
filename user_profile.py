"""
User Profile Management System
Handles user profile creation, storage, and management for ATS CV Builder
"""
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
import logging

from config import USER_PROFILE_PATH, DATA_DIR

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class UserProfile:
    """User profile data structure"""
    name: str
    title: str
    location: str
    email: str
    phone: str
    linkedin: str
    target_roles: List[str]
    industries: List[str]
    skills: List[str]
    achievements: List[str]
    education: List[str]
    certifications: List[str]
    auto_send: bool = False
    created_date: str = ""
    last_updated: str = ""
    
    def __post_init__(self):
        if not self.created_date:
            self.created_date = datetime.now().isoformat()
        self.last_updated = datetime.now().isoformat()

class ProfileManager:
    """Manages user profile operations"""
    
    def __init__(self, profile_path: Path = USER_PROFILE_PATH):
        self.profile_path = profile_path
        self.profile: Optional[UserProfile] = None
        
    def create_profile(self, profile_data: Dict[str, Any]) -> UserProfile:
        """Create a new user profile"""
        try:
            # Validate required fields
            required_fields = [
                'name', 'title', 'location', 'email', 'phone', 'linkedin',
                'target_roles', 'industries', 'skills', 'achievements',
                'education', 'certifications'
            ]
            
            for field in required_fields:
                if field not in profile_data:
                    raise ValueError(f"Missing required field: {field}")
            
            # Create profile object
            self.profile = UserProfile(**profile_data)
            
            # Save to file
            self.save_profile()
            
            logger.info(f"Profile created for {self.profile.name}")
            return self.profile
            
        except Exception as e:
            logger.error(f"Error creating profile: {str(e)}")
            raise
    
    def load_profile(self) -> Optional[UserProfile]:
        """Load existing user profile"""
        try:
            if not self.profile_path.exists():
                logger.warning("No profile file found")
                return None
            
            with open(self.profile_path, 'r', encoding='utf-8') as f:
                profile_data = json.load(f)
            
            self.profile = UserProfile(**profile_data)
            logger.info(f"Profile loaded for {self.profile.name}")
            return self.profile
            
        except Exception as e:
            logger.error(f"Error loading profile: {str(e)}")
            return None
    
    def save_profile(self) -> bool:
        """Save current profile to file"""
        try:
            if not self.profile:
                raise ValueError("No profile to save")
            
            # Update last modified timestamp
            self.profile.last_updated = datetime.now().isoformat()
            
            # Ensure directory exists
            self.profile_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Save to JSON
            with open(self.profile_path, 'w', encoding='utf-8') as f:
                json.dump(asdict(self.profile), f, indent=2, ensure_ascii=False)
            
            logger.info("Profile saved successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error saving profile: {str(e)}")
            return False
    
    def update_profile(self, updates: Dict[str, Any]) -> bool:
        """Update existing profile with new data"""
        try:
            if not self.profile:
                raise ValueError("No profile loaded")
            
            # Update fields
            for key, value in updates.items():
                if hasattr(self.profile, key):
                    setattr(self.profile, key, value)
                else:
                    logger.warning(f"Unknown profile field: {key}")
            
            # Save updated profile
            return self.save_profile()
            
        except Exception as e:
            logger.error(f"Error updating profile: {str(e)}")
            return False
    
    def get_profile_summary(self) -> Dict[str, Any]:
        """Get a summary of the current profile"""
        if not self.profile:
            return {}
        
        return {
            "name": self.profile.name,
            "title": self.profile.title,
            "location": self.profile.location,
            "target_roles_count": len(self.profile.target_roles),
            "skills_count": len(self.profile.skills),
            "achievements_count": len(self.profile.achievements),
            "last_updated": self.profile.last_updated,
            "auto_send_enabled": self.profile.auto_send
        }
    
    def validate_profile(self) -> List[str]:
        """Validate profile completeness and return any issues"""
        issues = []
        
        if not self.profile:
            issues.append("No profile loaded")
            return issues
        
        # Check required fields
        if not self.profile.name or len(self.profile.name.strip()) < 2:
            issues.append("Name is required and must be at least 2 characters")
        
        if not self.profile.email or '@' not in self.profile.email:
            issues.append("Valid email address is required")
        
        if not self.profile.phone or len(self.profile.phone.strip()) < 10:
            issues.append("Valid phone number is required")
        
        if not self.profile.target_roles or len(self.profile.target_roles) == 0:
            issues.append("At least one target role is required")
        
        if not self.profile.skills or len(self.profile.skills) < 5:
            issues.append("At least 5 skills are required")
        
        if not self.profile.achievements or len(self.profile.achievements) < 2:
            issues.append("At least 2 achievements are required")
        
        return issues

def create_default_profile() -> Dict[str, Any]:
    """Create default profile structure based on provided example"""
    return {
        "name": "Lanre Joshua Oguntuase",
        "title": "Program Management & Social Development Specialist",
        "location": "Lagos, Nigeria",
        "email": "lanretuasebiz2024@gmail.com",
        "phone": "+2347031604687",
        "linkedin": "linkedin.com/in/lanre-oguntuase",
        "target_roles": [
            "Programme Manager", 
            "PMO Analyst", 
            "Partnerships Manager",
            "Project Coordinator",
            "Social Development Specialist",
            "Community Engagement Manager"
        ],
        "industries": [
            "NGOs", 
            "Humanitarian", 
            "Social Impact",
            "International Development",
            "Non-Profit Organizations",
            "Community Development"
        ],
        "skills": [
            "Programme Development", 
            "MEAL (Monitoring, Evaluation, Accountability & Learning)", 
            "Trauma Healing Facilitation", 
            "Community Engagement", 
            "Data Analysis", 
            "Partnerships",
            "Project Management",
            "Stakeholder Management",
            "Grant Writing",
            "Capacity Building",
            "Strategic Planning",
            "Risk Management",
            "Budget Management",
            "Report Writing",
            "Training & Development"
        ],
        "achievements": [
            "Led Macedonian Call project distributing relief to 370+ households & 285 pupils, saving ₦5.3m",
            "Facilitated 50+ trauma healing sessions; improved participant recovery by 30%",
            "Coordinated campaigns reaching 10,000+ via radio; boosted event turnout 42%",
            "Managed multi-stakeholder partnerships with 15+ organizations for community development",
            "Developed and implemented MEAL frameworks resulting in 25% improvement in project outcomes",
            "Trained 100+ community volunteers in trauma healing and psychosocial support"
        ],
        "education": [
            "B.Eng. Agricultural Engineering – Federal University of Technology Akure (FUTA), 2014",
            "Diploma in Public Relations – BEEC Lagos, 2021"
        ],
        "certifications": [
            "MEALS Essentials Certification (2024)",
            "Advanced Trauma Healing Certification (2022)", 
            "Public Relations Diploma (2021)",
            "Project Management Professional (PMP) - In Progress",
            "Humanitarian Response Certification"
        ],
        "auto_send": False
    }

# Initialize profile manager
profile_manager = ProfileManager()

if __name__ == "__main__":
    # Example usage
    print("ATS CV Builder - User Profile Management")
    print("=" * 50)
    
    # Try to load existing profile
    profile = profile_manager.load_profile()
    
    if not profile:
        print("No existing profile found. Creating default profile...")
        default_data = create_default_profile()
        profile = profile_manager.create_profile(default_data)
    
    # Display profile summary
    summary = profile_manager.get_profile_summary()
    print("\nProfile Summary:")
    for key, value in summary.items():
        print(f"  {key}: {value}")
    
    # Validate profile
    issues = profile_manager.validate_profile()
    if issues:
        print("\nProfile Issues:")
        for issue in issues:
            print(f"  - {issue}")
    else:
        print("\n✅ Profile is complete and valid!")
