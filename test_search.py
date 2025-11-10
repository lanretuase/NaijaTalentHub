"""
Test Job Search - Simple version to demonstrate the ATS CV reviewer bot functionality
"""
import json
from datetime import datetime
from user_profile import profile_manager
from job_discovery import JobPosting

def create_sample_jobs():
    """Create sample jobs for demonstration"""
    sample_jobs = [
        {
            "title": "Programme Manager - Social Development",
            "company": "International NGO Foundation",
            "location": "Lagos, Nigeria",
            "description": "We are seeking an experienced Programme Manager to lead our social development initiatives in Nigeria. The role involves programme development, MEAL implementation, community engagement, and partnership management. The ideal candidate will have experience in trauma healing facilitation and data analysis.",
            "url": "https://example.com/job1",
            "source": "ReliefWeb",
            "posted_date": "2025-09-15",
            "salary": "NGN 2,500,000 - NGN 3,500,000",
            "requirements": [
                "Bachelor's degree in Social Sciences or related field",
                "5+ years experience in programme management",
                "Experience with MEAL frameworks",
                "Strong community engagement skills",
                "Data analysis capabilities"
            ],
            "recruiter_email": "hr@internationalngofoundation.org",
            "recruiter_name": "Sarah Johnson",
            "fit_score": 92.5
        },
        {
            "title": "Project Coordinator - Community Development",
            "company": "African Development Initiative",
            "location": "Abuja, Nigeria",
            "description": "Join our team as a Project Coordinator focusing on community development projects. This role requires strong project management skills, experience in trauma healing, and the ability to work with diverse communities. You will be responsible for coordinating multiple projects and ensuring successful implementation.",
            "url": "https://example.com/job2",
            "source": "Devex",
            "posted_date": "2025-09-14",
            "salary": "NGN 1,800,000 - NGN 2,200,000",
            "requirements": [
                "Degree in Development Studies or related field",
                "3+ years project coordination experience",
                "Community engagement experience",
                "Excellent communication skills"
            ],
            "recruiter_email": "recruitment@africandev.org",
            "recruiter_name": "Michael Adebayo",
            "fit_score": 88.0
        },
        {
            "title": "PMO Analyst - International Development",
            "company": "Global Impact Solutions",
            "location": "Remote (Nigeria-based)",
            "description": "We are looking for a PMO Analyst to support our international development programmes. The role involves data analysis, programme monitoring, and supporting project management activities. Experience with MEAL and trauma healing programmes is highly valued.",
            "url": "https://example.com/job3",
            "source": "LinkedIn",
            "posted_date": "2025-09-13",
            "salary": "₦2,000,000 - ₦2,800,000",
            "requirements": [
                "Bachelor's degree in relevant field",
                "Strong analytical skills",
                "Experience with programme monitoring",
                "Proficiency in data analysis tools"
            ],
            "recruiter_email": "careers@globalimpact.org",
            "recruiter_name": "Jennifer Williams",
            "fit_score": 85.5
        },
        {
            "title": "Social Development Specialist",
            "company": "United Nations Development Programme",
            "location": "Lagos, Nigeria",
            "description": "UNDP is seeking a Social Development Specialist to work on community-based programmes. The role involves programme development, implementation of social interventions, and working with vulnerable populations. Experience in trauma healing and community engagement is essential.",
            "url": "https://example.com/job4",
            "source": "ReliefWeb",
            "posted_date": "2025-09-12",
            "salary": "$45,000 - $55,000 USD",
            "requirements": [
                "Master's degree in Social Development or related field",
                "7+ years experience in social development",
                "Experience with vulnerable populations",
                "Strong programme development skills",
                "Trauma healing experience preferred"
            ],
            "recruiter_email": "recruitment@undp.org",
            "recruiter_name": "Dr. Amina Hassan",
            "fit_score": 94.0
        },
        {
            "title": "Partnerships Manager - Humanitarian Response",
            "company": "Oxfam International",
            "location": "Abuja, Nigeria",
            "description": "Lead partnership development and management for humanitarian response programmes. This role requires strong relationship building skills, experience in programme management, and the ability to work in challenging environments. Knowledge of MEAL frameworks and community engagement is essential.",
            "url": "https://example.com/job5",
            "source": "Indeed",
            "posted_date": "2025-09-11",
            "salary": "₦3,000,000 - ₦4,000,000",
            "requirements": [
                "Bachelor's degree in International Relations or related field",
                "5+ years partnerships experience",
                "Humanitarian sector experience",
                "Strong negotiation skills",
                "MEAL experience preferred"
            ],
            "recruiter_email": "hr.nigeria@oxfam.org",
            "recruiter_name": "David Okafor",
            "fit_score": 90.5
        }
    ]
    
    return sample_jobs

def main():
    """Run the test job search"""
    print("ATS CV Builder and Job Application Agent - Test Search")
    print("=" * 60)
    
    # Load user profile
    profile = profile_manager.load_profile()
    if profile:
        print(f"Profile: {profile.name} ({profile.title})")
        print(f"Location: {profile.location}")
        print(f"Target Roles: {', '.join(profile.target_roles[:3])}")
        print("=" * 60)
    
    # Get sample jobs
    sample_jobs = create_sample_jobs()
    
    print(f"\nFound {len(sample_jobs)} relevant jobs:")
    print("-" * 60)
    
    for i, job in enumerate(sample_jobs, 1):
        print(f"{i:2d}. {job['title']}")
        print(f"    Company: {job['company']}")
        print(f"    Location: {job['location']}")
        print(f"    Source: {job['source']}")
        print(f"    Salary: {job['salary']}")
        print(f"    Fit Score: {job['fit_score']}%")
        print(f"    Posted: {job['posted_date']}")
        print(f"    Recruiter: {job['recruiter_name']} ({job['recruiter_email']})")
        print(f"    URL: {job['url']}")
        print()
    
    print("=" * 60)
    print("Search Summary:")
    print(f"   - Total Jobs Found: {len(sample_jobs)}")
    print(f"   - Average Fit Score: {sum(job['fit_score'] for job in sample_jobs) / len(sample_jobs):.1f}%")
    print(f"   - High Fit Jobs (>90%): {len([j for j in sample_jobs if j['fit_score'] > 90])}")
    print(f"   - Sources: {len(set(job['source'] for job in sample_jobs))} platforms")
    
    print("\nNext Steps:")
    print("   1. Review job descriptions and requirements")
    print("   2. Run with --mode apply to generate tailored CVs and cover letters")
    print("   3. Use --mode dashboard to track applications")
    print("   4. Configure API keys for live job search")

if __name__ == "__main__":
    main()
