"""
ATS CV Builder and Job Application Agent - Demonstration Script
Shows the system capabilities and workflow
"""
import sys
from pathlib import Path

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

from main import ATSJobAgent
from user_profile import profile_manager
from job_discovery import JobPosting

def demo_system():
    """Demonstrate the ATS CV Builder system"""
    
    print("ATS CV Builder and Job Application Agent - DEMO")
    print("=" * 60)
    
    # Initialize agent
    agent = ATSJobAgent()
    if not agent.initialize():
        print("Failed to initialize agent")
        return
    
    print(f"\nProfile Loaded: {agent.profile.name}")
    print(f"Location: {agent.profile.location}")
    print(f"Target Roles: {', '.join(agent.profile.target_roles[:3])}")
    print(f"Key Skills: {', '.join(agent.profile.skills[:5])}")
    
    # Show profile validation
    issues = profile_manager.validate_profile()
    if issues:
        print("\nProfile Issues to Address:")
        for issue in issues:
            print(f"   • {issue}")
    else:
        print("\nProfile is complete and valid")
    
    # Demo 1: Generate Master Documents
    print("\nDEMO 1: Generating Master Documents")
    print("-" * 40)
    
    try:
        master_docs = agent.generate_master_documents()
        if master_docs.get('master_cv'):
            print(f"Master CV: {Path(master_docs['master_cv']).name}")
        if master_docs.get('master_cover_letter'):
            print(f"Master Cover Letter: {Path(master_docs['master_cover_letter']).name}")
    except Exception as e:
        print(f"Error generating master documents: {str(e)}")
    
    # Demo 2: Job Search Simulation
    print("\nDEMO 2: Job Search Simulation")
    print("-" * 40)
    
    # Create sample jobs for demonstration
    sample_jobs = [
        JobPosting(
            title="Programme Manager - Humanitarian Response",
            company="International Relief Organization",
            location="Lagos, Nigeria",
            description="Seeking experienced Programme Manager with MEAL expertise, community engagement skills, and trauma healing background. Lead humanitarian programming initiatives across multiple locations. Requires 5+ years experience in program management, stakeholder coordination, and data analysis.",
            url="https://example.com/job1",
            source="ReliefWeb",
            posted_date="2024-01-15",
            requirements=[
                "5+ years program management experience",
                "MEAL framework knowledge",
                "Community engagement expertise",
                "Trauma healing certification",
                "Data analysis skills"
            ],
            recruiter_name="Sarah Johnson",
            recruiter_email="sarah.johnson@iro.org",
            fit_score=92.5
        ),
        JobPosting(
            title="Project Coordinator - Social Development",
            company="Community Development Foundation",
            location="Abuja, Nigeria",
            description="Project Coordinator role focusing on community development initiatives, capacity building, and partnership management. Work with diverse stakeholders to implement social impact programs.",
            url="https://example.com/job2",
            source="Devex",
            posted_date="2024-01-14",
            requirements=[
                "Project coordination experience",
                "Partnership management",
                "Community development background",
                "Bachelor's degree required"
            ],
            recruiter_name="Michael Chen",
            recruiter_email="m.chen@cdf.org",
            fit_score=87.3
        ),
        JobPosting(
            title="PMO Analyst - Development Programs",
            company="Global Development Partners",
            location="Remote (Nigeria)",
            description="PMO Analyst position supporting program management office operations, data analysis, reporting, and strategic planning for development programs across West Africa.",
            url="https://example.com/job3",
            source="Indeed",
            posted_date="2024-01-13",
            requirements=[
                "PMO experience",
                "Data analysis skills",
                "Report writing",
                "Strategic planning"
            ],
            fit_score=78.9
        )
    ]
    
    print(f"Found {len(sample_jobs)} sample jobs:")
    for i, job in enumerate(sample_jobs, 1):
        print(f"{i}. {job.title}")
        print(f"   Company: {job.company}")
        print(f"   Fit Score: {job.fit_score}%")
        print(f"   Recruiter: {job.recruiter_name} ({job.recruiter_email})")
        print()
    
    # Demo 3: Application Generation
    print("DEMO 3: Application Generation")
    print("-" * 40)
    
    # Process the top job
    top_job = sample_jobs[0]
    print(f"Processing application for: {top_job.title}")
    
    try:
        success = agent._process_job_application(top_job, auto_apply=False)
        if success:
            print("Application created successfully")
            
            # Show what was created
            latest_app = agent.applications_created[-1]
            print(f"   CV: {Path(latest_app['cv_file']).name}")
            print(f"   Cover Letter: {Path(latest_app['cover_letter_file']).name}")
            print(f"   Email: {'Drafted' if latest_app['email_drafted'] else 'Not applicable'}")
            print(f"   Application ID: {latest_app['application_id']}")
        else:
            print("Application creation failed")
            
    except Exception as e:
        print(f"Error creating application: {str(e)}")
    
    # Demo 4: Application Dashboard
    print("\nDEMO 4: Application Dashboard")
    print("-" * 40)
    
    try:
        dashboard = agent.get_application_dashboard()
        
        stats = dashboard.get('application_stats', {})
        print(f"Total Applications: {stats.get('total_applications', 0)}")
        print(f"Response Rate: {stats.get('response_rate', 0)}%")
        print(f"Success Rate: {stats.get('success_rate', 0)}%")
        print(f"Average Fit Score: {stats.get('average_fit_score', 0)}")
        
        if stats.get('top_sources'):
            print(f"\nTop Job Sources:")
            for source, count in list(stats['top_sources'].items())[:3]:
                print(f"   • {source}: {count} applications")
                
    except Exception as e:
        print(f"Error generating dashboard: {str(e)}")
    
    # Demo 5: System Capabilities Summary
    print("\nDEMO 5: System Capabilities")
    print("-" * 40)
    
    capabilities = [
        "[OK] Automated job discovery from multiple sources",
        "[OK] Intelligent fit score calculation (60-100%)",
        "[OK] ATS-compliant CV generation with keyword optimization",
        "[OK] Tailored cover letter creation with mission alignment",
        "[OK] Professional email drafting with recruiter detection",
        "[OK] Comprehensive application tracking in Excel",
        "[OK] Follow-up scheduling and management",
        "[OK] Performance analytics and reporting",
        "[OK] Rate limiting and ethical guidelines",
        "[OK] Multi-format document output (.docx, .pdf)"
    ]
    
    for capability in capabilities:
        print(f"   {capability}")
    
    print("\nNext Steps:")
    print("   1. Run: python main.py --mode search --keywords 'Programme Manager'")
    print("   2. Run: python main.py --mode apply --max-jobs 5")
    print("   3. Run: python main.py --mode dashboard")
    print("   4. Check Generated_Applications/ folder for outputs")
    print("   5. Review Job_Application_Tracker.xlsx for tracking")
    
    print("\nATS CV Builder Demo Complete!")
    print("Ready for live job search and application automation.")

if __name__ == "__main__":
    demo_system()
