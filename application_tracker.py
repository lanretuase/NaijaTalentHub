"""
Application Tracking and Logging System
Manages job application records and tracks application status
"""
import pandas as pd
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
import logging
from dataclasses import dataclass, asdict
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils.dataframe import dataframe_to_rows

from config import JOB_TRACKER_PATH, TRACKING_CONFIG, DATA_DIR
from job_discovery import JobPosting
from user_profile import profile_manager

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ApplicationRecord:
    """Application record data structure"""
    application_id: str
    date_applied: str
    company: str
    job_title: str
    source: str
    location: str
    recruiter_name: str
    recruiter_email: str
    application_method: str
    cv_version: str
    cover_letter_version: str
    fit_score: float
    status: str
    follow_up_date: str
    response_date: str
    notes: str
    job_url: str = ""
    salary_range: str = ""
    created_timestamp: str = ""
    last_updated: str = ""
    
    def __post_init__(self):
        if not self.created_timestamp:
            self.created_timestamp = datetime.now().isoformat()
        self.last_updated = datetime.now().isoformat()

class ApplicationTracker:
    """Manages job application tracking and analytics"""
    
    def __init__(self, tracker_file: Path = JOB_TRACKER_PATH):
        self.tracker_file = tracker_file
        self.applications: List[ApplicationRecord] = []
        self.df: Optional[pd.DataFrame] = None
        
    def load_applications(self) -> bool:
        """Load existing applications from Excel file"""
        try:
            if self.tracker_file.exists():
                # Read Excel file
                self.df = pd.read_excel(self.tracker_file)
                
                # Convert to ApplicationRecord objects
                self.applications = []
                for _, row in self.df.iterrows():
                    app_record = ApplicationRecord(
                        application_id=str(row.get('Application ID', '')),
                        date_applied=str(row.get('Date Applied', '')),
                        company=str(row.get('Company', '')),
                        job_title=str(row.get('Job Title', '')),
                        source=str(row.get('Source', '')),
                        location=str(row.get('Location', '')),
                        recruiter_name=str(row.get('Recruiter Name', '')),
                        recruiter_email=str(row.get('Recruiter Email', '')),
                        application_method=str(row.get('Application Method', '')),
                        cv_version=str(row.get('CV Version', '')),
                        cover_letter_version=str(row.get('Cover Letter Version', '')),
                        fit_score=float(row.get('Fit Score', 0.0)),
                        status=str(row.get('Status', 'Applied')),
                        follow_up_date=str(row.get('Follow-up Date', '')),
                        response_date=str(row.get('Response Date', '')),
                        notes=str(row.get('Notes', '')),
                        job_url=str(row.get('Job URL', '')),
                        salary_range=str(row.get('Salary Range', ''))
                    )
                    self.applications.append(app_record)
                
                logger.info(f"Loaded {len(self.applications)} applications from tracker")
                return True
            else:
                logger.info("No existing tracker file found")
                self._create_new_tracker()
                return True
                
        except Exception as e:
            logger.error(f"Error loading applications: {str(e)}")
            return False
    
    def _create_new_tracker(self):
        """Create new tracker file with headers"""
        try:
            # Create DataFrame with column headers
            columns = [
                'Application ID', 'Date Applied', 'Company', 'Job Title', 'Source',
                'Location', 'Recruiter Name', 'Recruiter Email', 'Application Method',
                'CV Version', 'Cover Letter Version', 'Fit Score', 'Status',
                'Follow-up Date', 'Response Date', 'Notes', 'Job URL', 'Salary Range'
            ]
            
            self.df = pd.DataFrame(columns=columns)
            self.applications = []
            
            # Save empty tracker
            self.save_applications()
            
            logger.info("Created new application tracker")
            
        except Exception as e:
            logger.error(f"Error creating new tracker: {str(e)}")
    
    def add_application(self, job_posting: JobPosting, cv_file: str = "", 
                       cover_letter_file: str = "", application_method: str = "Email") -> str:
        """Add new application record"""
        try:
            # Generate application ID
            app_id = self._generate_application_id()
            
            # Calculate follow-up date
            follow_up_date = (datetime.now() + timedelta(days=TRACKING_CONFIG['follow_up_days'])).strftime('%Y-%m-%d')
            
            # Create application record
            app_record = ApplicationRecord(
                application_id=app_id,
                date_applied=datetime.now().strftime('%Y-%m-%d'),
                company=job_posting.company,
                job_title=job_posting.title,
                source=job_posting.source,
                location=job_posting.location,
                recruiter_name=job_posting.recruiter_name,
                recruiter_email=job_posting.recruiter_email,
                application_method=application_method,
                cv_version=Path(cv_file).name if cv_file else "",
                cover_letter_version=Path(cover_letter_file).name if cover_letter_file else "",
                fit_score=job_posting.fit_score,
                status="Applied",
                follow_up_date=follow_up_date,
                response_date="",
                notes="",
                job_url=job_posting.url,
                salary_range=job_posting.salary
            )
            
            # Add to applications list
            self.applications.append(app_record)
            
            # Save to file
            self.save_applications()
            
            logger.info(f"Added application record: {app_id} - {job_posting.title} at {job_posting.company}")
            return app_id
            
        except Exception as e:
            logger.error(f"Error adding application: {str(e)}")
            return ""
    
    def update_application_status(self, application_id: str, status: str, 
                                 response_date: str = "", notes: str = "") -> bool:
        """Update application status"""
        try:
            for app in self.applications:
                if app.application_id == application_id:
                    app.status = status
                    if response_date:
                        app.response_date = response_date
                    if notes:
                        app.notes = notes
                    app.last_updated = datetime.now().isoformat()
                    
                    self.save_applications()
                    logger.info(f"Updated application {application_id} status to {status}")
                    return True
            
            logger.warning(f"Application {application_id} not found")
            return False
            
        except Exception as e:
            logger.error(f"Error updating application status: {str(e)}")
            return False
    
    def get_applications_needing_followup(self) -> List[ApplicationRecord]:
        """Get applications that need follow-up"""
        today = datetime.now().date()
        followup_apps = []
        
        for app in self.applications:
            if app.follow_up_date and app.status in ["Applied", "Under Review"]:
                try:
                    followup_date = datetime.strptime(app.follow_up_date, '%Y-%m-%d').date()
                    if followup_date <= today:
                        followup_apps.append(app)
                except ValueError:
                    continue
        
        return followup_apps
    
    def get_application_statistics(self) -> Dict[str, Any]:
        """Get application statistics and analytics"""
        if not self.applications:
            return {}
        
        total_apps = len(self.applications)
        
        # Status breakdown
        status_counts = {}
        for app in self.applications:
            status_counts[app.status] = status_counts.get(app.status, 0) + 1
        
        # Response rate
        responses = len([app for app in self.applications if app.response_date])
        response_rate = (responses / total_apps) * 100 if total_apps > 0 else 0
        
        # Average fit score
        fit_scores = [app.fit_score for app in self.applications if app.fit_score > 0]
        avg_fit_score = sum(fit_scores) / len(fit_scores) if fit_scores else 0
        
        # Top sources
        source_counts = {}
        for app in self.applications:
            source_counts[app.source] = source_counts.get(app.source, 0) + 1
        
        # Recent activity (last 30 days)
        thirty_days_ago = datetime.now() - timedelta(days=30)
        recent_apps = [
            app for app in self.applications 
            if datetime.strptime(app.date_applied, '%Y-%m-%d') >= thirty_days_ago
        ]
        
        # Success metrics
        successful_statuses = ["Interview Scheduled", "Interview Completed", "Offer Received", "Accepted"]
        successful_apps = len([app for app in self.applications if app.status in successful_statuses])
        success_rate = (successful_apps / total_apps) * 100 if total_apps > 0 else 0
        
        return {
            "total_applications": total_apps,
            "status_breakdown": status_counts,
            "response_rate": round(response_rate, 1),
            "success_rate": round(success_rate, 1),
            "average_fit_score": round(avg_fit_score, 1),
            "top_sources": dict(sorted(source_counts.items(), key=lambda x: x[1], reverse=True)),
            "recent_applications": len(recent_apps),
            "applications_needing_followup": len(self.get_applications_needing_followup())
        }
    
    def save_applications(self) -> bool:
        """Save applications to Excel file"""
        try:
            # Convert applications to DataFrame
            app_data = []
            for app in self.applications:
                app_dict = {
                    'Application ID': app.application_id,
                    'Date Applied': app.date_applied,
                    'Company': app.company,
                    'Job Title': app.job_title,
                    'Source': app.source,
                    'Location': app.location,
                    'Recruiter Name': app.recruiter_name,
                    'Recruiter Email': app.recruiter_email,
                    'Application Method': app.application_method,
                    'CV Version': app.cv_version,
                    'Cover Letter Version': app.cover_letter_version,
                    'Fit Score': app.fit_score,
                    'Status': app.status,
                    'Follow-up Date': app.follow_up_date,
                    'Response Date': app.response_date,
                    'Notes': app.notes,
                    'Job URL': app.job_url,
                    'Salary Range': app.salary_range
                }
                app_data.append(app_dict)
            
            self.df = pd.DataFrame(app_data)
            
            # Save to Excel with formatting
            self._save_formatted_excel()
            
            logger.info(f"Saved {len(self.applications)} applications to tracker")
            return True
            
        except Exception as e:
            logger.error(f"Error saving applications: {str(e)}")
            return False
    
    def _save_formatted_excel(self):
        """Save Excel file with formatting"""
        try:
            with pd.ExcelWriter(self.tracker_file, engine='openpyxl') as writer:
                self.df.to_excel(writer, sheet_name='Applications', index=False)
                
                # Get workbook and worksheet
                workbook = writer.book
                worksheet = writer.sheets['Applications']
                
                # Define styles
                header_font = Font(bold=True, color="FFFFFF")
                header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
                
                # Format headers
                for cell in worksheet[1]:
                    cell.font = header_font
                    cell.fill = header_fill
                    cell.alignment = Alignment(horizontal="center")
                
                # Auto-adjust column widths
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width
                
                # Color-code status cells
                status_colors = {
                    "Applied": "FFEB9C",
                    "Under Review": "B7E1CD",
                    "Interview Scheduled": "A9D18E",
                    "Interview Completed": "70AD47",
                    "Offer Received": "00B050",
                    "Rejected": "FFC7CE",
                    "Accepted": "00B0F0"
                }
                
                status_col = None
                for idx, cell in enumerate(worksheet[1], 1):
                    if cell.value == "Status":
                        status_col = idx
                        break
                
                if status_col:
                    for row in range(2, worksheet.max_row + 1):
                        status_cell = worksheet.cell(row=row, column=status_col)
                        status_value = status_cell.value
                        
                        if status_value in status_colors:
                            status_cell.fill = PatternFill(
                                start_color=status_colors[status_value],
                                end_color=status_colors[status_value],
                                fill_type="solid"
                            )
            
        except Exception as e:
            logger.error(f"Error formatting Excel file: {str(e)}")
            # Fallback to simple save
            self.df.to_excel(self.tracker_file, index=False)
    
    def _generate_application_id(self) -> str:
        """Generate unique application ID"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        sequence = len(self.applications) + 1
        return f"APP_{timestamp}_{sequence:03d}"
    
    def export_applications_json(self, filename: str = None) -> str:
        """Export applications to JSON for backup"""
        try:
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"applications_backup_{timestamp}.json"
            
            filepath = DATA_DIR / filename
            
            # Convert applications to dictionaries
            app_data = [asdict(app) for app in self.applications]
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(app_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Exported applications to {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Error exporting applications: {str(e)}")
            return ""
    
    def generate_weekly_report(self) -> Dict[str, Any]:
        """Generate weekly application report"""
        try:
            # Get last 7 days of applications
            week_ago = datetime.now() - timedelta(days=7)
            weekly_apps = [
                app for app in self.applications
                if datetime.strptime(app.date_applied, '%Y-%m-%d') >= week_ago
            ]
            
            # Calculate metrics
            total_weekly = len(weekly_apps)
            avg_fit_score = sum(app.fit_score for app in weekly_apps) / total_weekly if total_weekly > 0 else 0
            
            # Source breakdown
            sources = {}
            for app in weekly_apps:
                sources[app.source] = sources.get(app.source, 0) + 1
            
            # Status updates this week
            status_updates = [
                app for app in self.applications
                if app.response_date and datetime.strptime(app.response_date, '%Y-%m-%d') >= week_ago
            ]
            
            report = {
                "week_ending": datetime.now().strftime('%Y-%m-%d'),
                "applications_submitted": total_weekly,
                "average_fit_score": round(avg_fit_score, 1),
                "source_breakdown": sources,
                "responses_received": len(status_updates),
                "follow_ups_needed": len(self.get_applications_needing_followup()),
                "total_active_applications": len([app for app in self.applications if app.status in ["Applied", "Under Review"]])
            }
            
            return report
            
        except Exception as e:
            logger.error(f"Error generating weekly report: {str(e)}")
            return {}

# Global tracker instance
application_tracker = ApplicationTracker()

def track_application(job_posting: JobPosting, cv_file: str = "", 
                     cover_letter_file: str = "", application_method: str = "Email") -> str:
    """Main function to track a new application"""
    return application_tracker.add_application(job_posting, cv_file, cover_letter_file, application_method)

def update_application(application_id: str, status: str, response_date: str = "", notes: str = "") -> bool:
    """Update application status"""
    return application_tracker.update_application_status(application_id, status, response_date, notes)

def get_application_stats() -> Dict[str, Any]:
    """Get application statistics"""
    return application_tracker.get_application_statistics()

if __name__ == "__main__":
    print("Application Tracker - Testing")
    print("=" * 50)
    
    # Load existing applications
    application_tracker.load_applications()
    
    # Display statistics
    stats = application_tracker.get_application_statistics()
    print("\nApplication Statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    # Test adding a sample application
    from job_discovery import JobPosting
    
    sample_job = JobPosting(
        title="Test Programme Manager",
        company="Test Organization",
        location="Lagos, Nigeria",
        description="Test job description",
        url="https://example.com/job",
        source="Test",
        posted_date="2024-01-01",
        fit_score=85.0,
        recruiter_name="Test Recruiter",
        recruiter_email="test@example.com"
    )
    
    app_id = application_tracker.add_application(sample_job)
    print(f"\nTest application added: {app_id}")
    
    # Generate weekly report
    weekly_report = application_tracker.generate_weekly_report()
    print(f"\nWeekly Report: {weekly_report}")
