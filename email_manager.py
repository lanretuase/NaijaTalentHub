"""
Email Management System
Handles email drafting, sending, and recruiter communication
"""
import smtplib
import email
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
import logging
import re

from config import EMAIL_CONFIG, OUTPUT_DIR, LOGS_DIR
from user_profile import profile_manager, UserProfile
from job_discovery import JobPosting

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmailManager:
    """Manages email operations for job applications"""
    
    def __init__(self):
        self.profile: Optional[UserProfile] = None
        self.smtp_server = None
        
    def draft_application_email(self, job_posting: JobPosting, cv_file: str, 
                               cover_letter_file: str, custom_message: str = "") -> Dict[str, str]:
        """Draft application email with attachments"""
        try:
            # Load user profile
            self.profile = profile_manager.load_profile()
            if not self.profile:
                raise ValueError("No user profile found")
            
            # Generate email content
            email_content = self._generate_email_content(job_posting, custom_message)
            
            # Create email structure
            email_data = {
                "to": job_posting.recruiter_email or "hr@company.com",
                "cc": "",
                "bcc": "",
                "subject": self._generate_subject(job_posting),
                "body": email_content,
                "attachments": [cv_file, cover_letter_file],
                "signature": self._generate_signature()
            }
            
            # Save draft to file
            draft_file = self._save_email_draft(email_data, job_posting)
            
            logger.info(f"Email draft created: {draft_file}")
            return {
                "draft_file": draft_file,
                "email_data": email_data
            }
            
        except Exception as e:
            logger.error(f"Error drafting email: {str(e)}")
            raise
    
    def send_application_email(self, email_data: Dict[str, str], 
                              smtp_config: Dict[str, Any] = None) -> bool:
        """Send application email"""
        try:
            if not EMAIL_CONFIG['auto_send']:
                logger.info("Auto-send disabled. Email draft created only.")
                return False
            
            # Use provided SMTP config or default
            config = smtp_config or EMAIL_CONFIG
            
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.profile.email
            msg['To'] = email_data['to']
            msg['Subject'] = email_data['subject']
            
            if email_data.get('cc'):
                msg['Cc'] = email_data['cc']
            
            # Add body
            body = email_data['body'] + "\n\n" + email_data['signature']
            msg.attach(MIMEText(body, 'plain'))
            
            # Add attachments
            for attachment_path in email_data['attachments']:
                if attachment_path and Path(attachment_path).exists():
                    self._add_attachment(msg, attachment_path)
            
            # Connect to SMTP server
            server = smtplib.SMTP(config['smtp_server'], config['smtp_port'])
            
            if config['use_tls']:
                server.starttls()
            
            # Login (requires email password from environment)
            email_password = os.getenv('EMAIL_PASSWORD')
            if not email_password:
                logger.error("Email password not found in environment variables")
                return False
            
            server.login(self.profile.email, email_password)
            
            # Send email
            recipients = [email_data['to']]
            if email_data.get('cc'):
                recipients.extend(email_data['cc'].split(','))
            
            server.sendmail(self.profile.email, recipients, msg.as_string())
            server.quit()
            
            logger.info(f"Email sent successfully to {email_data['to']}")
            
            # Log sent email
            self._log_sent_email(email_data)
            
            return True
            
        except Exception as e:
            logger.error(f"Error sending email: {str(e)}")
            return False
    
    def _generate_email_content(self, job_posting: JobPosting, custom_message: str = "") -> str:
        """Generate email body content"""
        
        if custom_message:
            return custom_message
        
        # Standard application email template
        template = f"""Dear {job_posting.recruiter_name or 'Hiring Manager'},

I hope this email finds you well. I am writing to express my strong interest in the {job_posting.title} position at {job_posting.company}.

As a {self.profile.title} with extensive experience in {', '.join(self.profile.skills[:3])}, I am excited about the opportunity to contribute to your organization's mission. My background in {', '.join(self.profile.industries[:2])} has equipped me with the skills and expertise needed to excel in this role.

Please find attached my CV and cover letter for your review. I have tailored these documents specifically for this position, highlighting my relevant experience and achievements that align with your requirements.

Key highlights of my qualifications include:
• {self.profile.achievements[0] if self.profile.achievements else 'Proven track record in program management'}
• {self.profile.achievements[1] if len(self.profile.achievements) > 1 else 'Strong analytical and problem-solving skills'}
• {self.profile.achievements[2] if len(self.profile.achievements) > 2 else 'Excellent stakeholder management capabilities'}

I am immediately available for an interview and can start work upon selection. I would welcome the opportunity to discuss how my experience and passion for {job_posting.company}'s work can contribute to your team's success.

Thank you for considering my application. I look forward to hearing from you soon."""

        return template
    
    def _generate_subject(self, job_posting: JobPosting) -> str:
        """Generate email subject line"""
        return EMAIL_CONFIG['default_subject_template'].format(
            job_title=job_posting.title,
            user_name=self.profile.name
        )
    
    def _generate_signature(self) -> str:
        """Generate email signature"""
        return EMAIL_CONFIG['signature'].format(
            user_name=self.profile.name,
            phone=self.profile.phone,
            email=self.profile.email,
            linkedin=self.profile.linkedin
        )
    
    def _add_attachment(self, msg: MIMEMultipart, file_path: str):
        """Add file attachment to email"""
        try:
            with open(file_path, "rb") as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
            
            encoders.encode_base64(part)
            
            filename = Path(file_path).name
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {filename}'
            )
            
            msg.attach(part)
            
        except Exception as e:
            logger.error(f"Error adding attachment {file_path}: {str(e)}")
    
    def _save_email_draft(self, email_data: Dict[str, str], job_posting: JobPosting) -> str:
        """Save email draft to file"""
        try:
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            company_clean = re.sub(r'[^\w\s-]', '', job_posting.company).replace(' ', '_')
            filename = f"Email_Draft_{company_clean}_{timestamp}.eml"
            filepath = OUTPUT_DIR / filename
            
            # Create email message
            msg = MIMEMultipart()
            msg['From'] = self.profile.email
            msg['To'] = email_data['to']
            msg['Subject'] = email_data['subject']
            msg['Date'] = email.utils.formatdate(localtime=True)
            
            # Add body
            body = email_data['body'] + "\n\n" + email_data['signature']
            msg.attach(MIMEText(body, 'plain'))
            
            # Save to file
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(msg.as_string())
            
            # Also save human-readable version
            readable_file = filepath.with_suffix('.txt')
            with open(readable_file, 'w', encoding='utf-8') as f:
                f.write(f"To: {email_data['to']}\n")
                f.write(f"Subject: {email_data['subject']}\n")
                f.write(f"Attachments: {', '.join([Path(att).name for att in email_data['attachments']])}\n")
                f.write(f"\n{'-'*50}\n\n")
                f.write(body)
            
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Error saving email draft: {str(e)}")
            return ""
    
    def _log_sent_email(self, email_data: Dict[str, str]):
        """Log sent email details"""
        try:
            log_file = LOGS_DIR / "sent_emails.log"
            
            with open(log_file, 'a', encoding='utf-8') as f:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                f.write(f"{timestamp} | TO: {email_data['to']} | SUBJECT: {email_data['subject']}\n")
            
        except Exception as e:
            logger.error(f"Error logging sent email: {str(e)}")
    
    def extract_recruiter_emails(self, job_descriptions: List[str]) -> List[Tuple[str, str]]:
        """Extract recruiter emails from job descriptions"""
        emails_found = []
        
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        
        for description in job_descriptions:
            emails = re.findall(email_pattern, description)
            
            for email_addr in emails:
                # Try to find associated name
                name = self._extract_name_near_email(description, email_addr)
                emails_found.append((email_addr, name))
        
        return list(set(emails_found))  # Remove duplicates
    
    def _extract_name_near_email(self, text: str, email_addr: str) -> str:
        """Extract name associated with email address"""
        
        # Look for patterns like "Contact John Doe at john.doe@company.com"
        patterns = [
            rf'contact\s+([A-Za-z\s]+)\s+at\s+{re.escape(email_addr)}',
            rf'([A-Za-z\s]+)\s*[:\-]\s*{re.escape(email_addr)}',
            rf'{re.escape(email_addr)}\s*[:\-]\s*([A-Za-z\s]+)',
            rf'reach out to\s+([A-Za-z\s]+).*{re.escape(email_addr)}'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                name = match.group(1).strip()
                # Clean up the name
                name = re.sub(r'[^\w\s]', '', name).strip()
                if len(name) > 2 and len(name) < 50:
                    return name
        
        return ""
    
    def create_follow_up_email(self, original_application_id: str, job_posting: JobPosting) -> Dict[str, str]:
        """Create follow-up email for existing application"""
        try:
            self.profile = profile_manager.load_profile()
            if not self.profile:
                raise ValueError("No user profile found")
            
            # Generate follow-up content
            follow_up_content = f"""Dear {job_posting.recruiter_name or 'Hiring Manager'},

I hope this email finds you well. I am writing to follow up on my application for the {job_posting.title} position at {job_posting.company}, which I submitted on [APPLICATION_DATE].

I remain very interested in this opportunity and believe my experience in {', '.join(self.profile.skills[:3])} would be valuable to your team. I wanted to reiterate my enthusiasm for the role and inquire about the status of my application.

If you need any additional information or would like to schedule an interview, I am available at your convenience. I am excited about the possibility of contributing to {job_posting.company}'s mission and would welcome the opportunity to discuss my qualifications further.

Thank you for your time and consideration. I look forward to hearing from you.

Best regards,
{self.profile.name}"""

            email_data = {
                "to": job_posting.recruiter_email or "hr@company.com",
                "subject": f"Follow-up: Application for {job_posting.title} Position - {self.profile.name}",
                "body": follow_up_content,
                "attachments": [],
                "signature": self._generate_signature()
            }
            
            # Save follow-up draft
            draft_file = self._save_email_draft(email_data, job_posting)
            
            return {
                "draft_file": draft_file,
                "email_data": email_data
            }
            
        except Exception as e:
            logger.error(f"Error creating follow-up email: {str(e)}")
            raise
    
    def validate_email_setup(self) -> Dict[str, bool]:
        """Validate email configuration and credentials"""
        validation_results = {
            "profile_loaded": False,
            "smtp_config_valid": False,
            "email_password_available": False,
            "test_connection": False
        }
        
        try:
            # Check profile
            self.profile = profile_manager.load_profile()
            validation_results["profile_loaded"] = self.profile is not None
            
            # Check SMTP config
            required_keys = ['smtp_server', 'smtp_port', 'use_tls']
            validation_results["smtp_config_valid"] = all(
                key in EMAIL_CONFIG for key in required_keys
            )
            
            # Check email password
            validation_results["email_password_available"] = bool(os.getenv('EMAIL_PASSWORD'))
            
            # Test SMTP connection (if credentials available)
            if validation_results["email_password_available"] and self.profile:
                try:
                    server = smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port'])
                    if EMAIL_CONFIG['use_tls']:
                        server.starttls()
                    server.login(self.profile.email, os.getenv('EMAIL_PASSWORD'))
                    server.quit()
                    validation_results["test_connection"] = True
                except:
                    validation_results["test_connection"] = False
            
        except Exception as e:
            logger.error(f"Error validating email setup: {str(e)}")
        
        return validation_results

# Global email manager instance
email_manager = EmailManager()

def draft_application_email(job_posting: JobPosting, cv_file: str, cover_letter_file: str) -> Dict[str, str]:
    """Main function to draft application email"""
    return email_manager.draft_application_email(job_posting, cv_file, cover_letter_file)

def send_application_email(email_data: Dict[str, str]) -> bool:
    """Send application email"""
    return email_manager.send_application_email(email_data)

def create_follow_up_email(application_id: str, job_posting: JobPosting) -> Dict[str, str]:
    """Create follow-up email"""
    return email_manager.create_follow_up_email(application_id, job_posting)

if __name__ == "__main__":
    print("Email Manager - Testing")
    print("=" * 50)
    
    # Validate email setup
    validation = email_manager.validate_email_setup()
    print("\nEmail Setup Validation:")
    for check, result in validation.items():
        status = "✅" if result else "❌"
        print(f"  {check}: {status}")
    
    # Test email drafting
    from job_discovery import JobPosting
    
    sample_job = JobPosting(
        title="Programme Manager",
        company="Test Organization",
        location="Lagos, Nigeria",
        description="Test job description",
        url="https://example.com/job",
        source="Test",
        posted_date="2024-01-01",
        recruiter_name="Jane Smith",
        recruiter_email="jane.smith@testorg.com"
    )
    
    try:
        draft_result = email_manager.draft_application_email(
            sample_job, 
            "test_cv.docx", 
            "test_cover_letter.docx"
        )
        print(f"\nEmail draft created: {draft_result['draft_file']}")
    except Exception as e:
        print(f"Error creating draft: {str(e)}")
