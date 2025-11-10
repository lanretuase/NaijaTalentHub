"""
ATS CV Builder and Job Application Agent
Main orchestrator for automated job search, CV generation, and application management
"""
import asyncio
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
import argparse
import json

# Import all modules
from config import *
from user_profile import profile_manager, create_default_profile
from job_discovery import search_jobs, JobPosting
from cv_generator import generate_cv_for_job, generate_master_cv
from cover_letter_generator import generate_cover_letter_for_job
from application_tracker import application_tracker, track_application
from email_manager import email_manager, draft_application_email

# Set up logging
log_file = LOGS_DIR / f"ats_agent_{datetime.now().strftime('%Y%m%d')}.log"
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ATSJobAgent:
    """Main ATS CV Builder and Job Application Agent"""
    
    def __init__(self):
        self.profile = None
        self.jobs_found = []
        self.applications_created = []
        
    def initialize(self) -> bool:
        """Initialize the agent and load user profile"""
        try:
            logger.info("🚀 Initializing ATS CV Builder and Job Application Agent")
            
            # Load or create user profile
            self.profile = profile_manager.load_profile()
            
            if not self.profile:
                logger.info("No profile found. Creating default profile...")
                default_data = create_default_profile()
                self.profile = profile_manager.create_profile(default_data)
            
            # Validate profile
            issues = profile_manager.validate_profile()
            if issues:
                logger.warning("Profile validation issues:")
                for issue in issues:
                    logger.warning(f"  - {issue}")
            
            # Load existing applications
            application_tracker.load_applications()
            
            logger.info(f"✅ Agent initialized for {self.profile.name}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error initializing agent: {str(e)}")
            return False
    
    def search_and_apply(self, keywords: List[str] = None, location: str = "", 
                        max_jobs: int = 20, auto_apply: bool = False) -> Dict[str, Any]:
        """Main workflow: Search jobs and create applications"""
        try:
            logger.info("🔍 Starting job search and application process")
            
            # Use profile target roles if no keywords provided
            if not keywords:
                keywords = self.profile.target_roles
            
            # Search for jobs
            logger.info(f"Searching for jobs with keywords: {keywords}")
            self.jobs_found = search_jobs(keywords, location, max_jobs)
            
            if not self.jobs_found:
                logger.warning("No jobs found matching criteria")
                return {"jobs_found": 0, "applications_created": 0}
            
            logger.info(f"Found {len(self.jobs_found)} jobs")
            
            # Filter jobs by fit score
            min_fit_score = JOB_SEARCH_CONFIG['search_params']['min_fit_score']
            qualified_jobs = [job for job in self.jobs_found if job.fit_score >= min_fit_score]
            
            logger.info(f"Filtered to {len(qualified_jobs)} jobs with fit score >= {min_fit_score}")
            
            # Process each qualified job
            applications_created = 0
            for job in qualified_jobs:
                try:
                    success = self._process_job_application(job, auto_apply)
                    if success:
                        applications_created += 1
                        
                    # Rate limiting
                    if applications_created >= RATE_LIMITS['applications_per_day']:
                        logger.info(f"Reached daily application limit ({RATE_LIMITS['applications_per_day']})")
                        break
                        
                except Exception as e:
                    logger.error(f"Error processing job {job.title} at {job.company}: {str(e)}")
                    continue
            
            # Generate summary report
            summary = {
                "jobs_found": len(self.jobs_found),
                "qualified_jobs": len(qualified_jobs),
                "applications_created": applications_created,
                "top_jobs": [
                    {
                        "title": job.title,
                        "company": job.company,
                        "fit_score": job.fit_score,
                        "source": job.source
                    }
                    for job in sorted(qualified_jobs, key=lambda x: x.fit_score, reverse=True)[:5]
                ]
            }
            
            logger.info(f"✅ Process completed: {applications_created} applications created")
            return summary
            
        except Exception as e:
            logger.error(f"❌ Error in search and apply process: {str(e)}")
            return {"error": str(e)}
    
    def _process_job_application(self, job: JobPosting, auto_apply: bool = False) -> bool:
        """Process a single job application"""
        try:
            logger.info(f"📝 Processing application for {job.title} at {job.company}")
            
            # Generate tailored CV
            logger.info("Generating tailored CV...")
            cv_files = generate_cv_for_job(job, "docx")
            cv_file = cv_files.get("docx", "")
            
            # Generate cover letter
            logger.info("Generating cover letter...")
            cover_letter_files = generate_cover_letter_for_job(job, "docx")
            cover_letter_file = cover_letter_files.get("docx", "")
            
            # Determine application method
            application_method = "Email" if job.recruiter_email else "Portal"
            
            # Track application
            app_id = track_application(job, cv_file, cover_letter_file, application_method)
            
            # Draft email if recruiter email available
            email_drafted = False
            if job.recruiter_email:
                try:
                    email_result = draft_application_email(job, cv_file, cover_letter_file)
                    email_drafted = True
                    
                    # Send email if auto_apply is enabled
                    if auto_apply and EMAIL_CONFIG['auto_send']:
                        sent = email_manager.send_application_email(email_result['email_data'])
                        if sent:
                            logger.info(f"📧 Email sent to {job.recruiter_email}")
                        else:
                            logger.warning("Email sending failed")
                    else:
                        logger.info(f"📧 Email draft created: {email_result['draft_file']}")
                        
                except Exception as e:
                    logger.error(f"Error with email: {str(e)}")
            
            # Log application details
            self.applications_created.append({
                "application_id": app_id,
                "job": job,
                "cv_file": cv_file,
                "cover_letter_file": cover_letter_file,
                "email_drafted": email_drafted,
                "application_method": application_method
            })
            
            logger.info(f"✅ Application {app_id} created successfully")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error processing application: {str(e)}")
            return False
    
    def generate_master_documents(self) -> Dict[str, str]:
        """Generate master CV and cover letter templates"""
        try:
            logger.info("📄 Generating master documents")
            
            # Generate master CV
            master_cv = generate_master_cv()
            
            # For master cover letter, use a generic job posting
            generic_job = JobPosting(
                title="Target Position",
                company="Target Organization",
                location=self.profile.location,
                description="Generic position description for master cover letter",
                url="",
                source="Master",
                posted_date=""
            )
            
            master_cover_letter = generate_cover_letter_for_job(generic_job, "docx")
            
            result = {
                "master_cv": master_cv.get("docx", ""),
                "master_cover_letter": master_cover_letter.get("docx", "")
            }
            
            logger.info("✅ Master documents generated")
            return result
            
        except Exception as e:
            logger.error(f"❌ Error generating master documents: {str(e)}")
            return {}
    
    def get_application_dashboard(self) -> Dict[str, Any]:
        """Get application dashboard with statistics and insights"""
        try:
            # Get application statistics
            stats = application_tracker.get_application_statistics()
            
            # Get applications needing follow-up
            followup_apps = application_tracker.get_applications_needing_followup()
            
            # Generate weekly report
            weekly_report = application_tracker.generate_weekly_report()
            
            # Get recent jobs found
            recent_jobs = [
                {
                    "title": job.title,
                    "company": job.company,
                    "fit_score": job.fit_score,
                    "source": job.source,
                    "recruiter_email": job.recruiter_email
                }
                for job in self.jobs_found[-10:]  # Last 10 jobs
            ]
            
            dashboard = {
                "profile_summary": profile_manager.get_profile_summary(),
                "application_stats": stats,
                "follow_up_needed": len(followup_apps),
                "weekly_report": weekly_report,
                "recent_jobs": recent_jobs,
                "last_updated": datetime.now().isoformat()
            }
            
            return dashboard
            
        except Exception as e:
            logger.error(f"Error generating dashboard: {str(e)}")
            return {}
    
    def update_profile(self, updates: Dict[str, Any]) -> bool:
        """Update user profile with new information"""
        try:
            success = profile_manager.update_profile(updates)
            if success:
                self.profile = profile_manager.profile
                logger.info("Profile updated successfully")
            return success
        except Exception as e:
            logger.error(f"Error updating profile: {str(e)}")
            return False
    
    def search_jobs_only(self, keywords: List[str] = None, location: str = "", 
                        max_jobs: int = 50) -> List[Dict[str, Any]]:
        """Search for jobs without creating applications"""
        try:
            if not keywords:
                keywords = self.profile.target_roles
            
            self.jobs_found = search_jobs(keywords, location, max_jobs)
            
            # Convert to serializable format
            jobs_data = []
            for job in self.jobs_found:
                jobs_data.append({
                    "title": job.title,
                    "company": job.company,
                    "location": job.location,
                    "fit_score": job.fit_score,
                    "source": job.source,
                    "url": job.url,
                    "posted_date": job.posted_date,
                    "recruiter_email": job.recruiter_email,
                    "recruiter_name": job.recruiter_name,
                    "requirements": job.requirements[:5]  # Limit requirements
                })
            
            return jobs_data
            
        except Exception as e:
            logger.error(f"Error searching jobs: {str(e)}")
            return []

def main():
    """Main entry point with command line interface"""
    parser = argparse.ArgumentParser(description="ATS CV Builder and Job Application Agent")
    parser.add_argument("--mode", choices=["search", "apply", "dashboard", "master", "profile"], 
                       default="apply", help="Operation mode")
    parser.add_argument("--keywords", nargs="+", help="Job search keywords")
    parser.add_argument("--location", default="", help="Job location")
    parser.add_argument("--max-jobs", type=int, default=20, help="Maximum jobs to process")
    parser.add_argument("--auto-apply", action="store_true", help="Automatically send applications")
    
    args = parser.parse_args()
    
    # Initialize agent
    agent = ATSJobAgent()
    if not agent.initialize():
        print("Failed to initialize agent")
        return
    
    print("ATS CV Builder and Job Application Agent")
    print(f"Profile: {agent.profile.name} ({agent.profile.title})")
    print("=" * 60)
    
    if args.mode == "search":
        # Search jobs only
        jobs = agent.search_jobs_only(args.keywords, args.location, args.max_jobs)
        print(f"\nFound {len(jobs)} jobs:")
        for i, job in enumerate(jobs[:10], 1):
            print(f"{i:2d}. {job['title']} at {job['company']} (Fit: {job['fit_score']}%)")
    
    elif args.mode == "apply":
        # Search and apply
        result = agent.search_and_apply(args.keywords, args.location, args.max_jobs, args.auto_apply)
        print(f"\nResults:")
        print(f"   Jobs found: {result.get('jobs_found', 0)}")
        print(f"   Applications created: {result.get('applications_created', 0)}")
        
        if result.get('top_jobs'):
            print(f"\nTop Jobs:")
            for job in result['top_jobs']:
                print(f"   • {job['title']} at {job['company']} (Fit: {job['fit_score']}%)")
    
    elif args.mode == "dashboard":
        # Show dashboard
        dashboard = agent.get_application_dashboard()
        print(f"\nApplication Dashboard")
        
        stats = dashboard.get('application_stats', {})
        print(f"   Total Applications: {stats.get('total_applications', 0)}")
        print(f"   Response Rate: {stats.get('response_rate', 0)}%")
        print(f"   Success Rate: {stats.get('success_rate', 0)}%")
        print(f"   Follow-ups Needed: {dashboard.get('follow_up_needed', 0)}")
        
        if stats.get('top_sources'):
            print(f"\nTop Sources:")
            for source, count in list(stats['top_sources'].items())[:3]:
                print(f"   • {source}: {count} applications")
    
    elif args.mode == "master":
        # Generate master documents
        master_docs = agent.generate_master_documents()
        print(f"\nMaster Documents Generated:")
        if master_docs.get('master_cv'):
            print(f"   CV: {master_docs['master_cv']}")
        if master_docs.get('master_cover_letter'):
            print(f"   Cover Letter: {master_docs['master_cover_letter']}")
    
    elif args.mode == "profile":
        # Show profile information
        summary = profile_manager.get_profile_summary()
        print(f"\nProfile Information:")
        for key, value in summary.items():
            print(f"   {key}: {value}")
        
        # Validate profile
        issues = profile_manager.validate_profile()
        if issues:
            print(f"\nProfile Issues:")
            for issue in issues:
                print(f"   • {issue}")
        else:
            print(f"\nProfile is complete and valid")

if __name__ == "__main__":
    main()