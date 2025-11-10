"""
NaijaTalentHub - World-Class Job Platform for Nigerian Youth
Main Flask Application
"""
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import os
import json
from typing import Dict, List, Optional

# Import existing modules
from job_discovery import search_jobs, JobPosting
from cv_generator import generate_cv_for_job, generate_master_cv
from user_profile import profile_manager
from application_tracker import application_tracker
from cover_letter_generator import CoverLetterGenerator
from interview_coach import InterviewCoach
from comprehensive_cv_generator import generate_comprehensive_cv

app = Flask(__name__)
app.config['SECRET_KEY'] = 'naijatalent-secret-key-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///naijatalent.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    first_name = db.Column(db.String(80), nullable=False)
    last_name = db.Column(db.String(80), nullable=False)
    phone = db.Column(db.String(20))
    location = db.Column(db.String(100))
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    is_premium = db.Column(db.Boolean, default=False)
    subscription_end = db.Column(db.DateTime)
    
    # Profile fields
    skills = db.Column(db.Text)  # JSON string
    experience_years = db.Column(db.Integer, default=0)
    education_level = db.Column(db.String(50))
    industry_preference = db.Column(db.String(100))
    salary_expectation = db.Column(db.Integer)
    
    # Relationships
    job_applications = db.relationship('JobApplication', backref='user', lazy=True)
    saved_jobs = db.relationship('SavedJob', backref='user', lazy=True)

class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    company = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    requirements = db.Column(db.Text)
    salary_min = db.Column(db.Integer)
    salary_max = db.Column(db.Integer)
    job_type = db.Column(db.String(50))  # Full-time, Part-time, Contract
    industry = db.Column(db.String(100))
    source_url = db.Column(db.String(500))
    source_platform = db.Column(db.String(50))
    date_posted = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    applications = db.relationship('JobApplication', backref='job', lazy=True)
    saved_by = db.relationship('SavedJob', backref='job', lazy=True)

class JobApplication(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey('job.id'), nullable=False)
    status = db.Column(db.String(50), default='Applied')  # Applied, Under Review, Interview, Rejected, Offer
    date_applied = db.Column(db.DateTime, default=datetime.utcnow)
    cv_version = db.Column(db.String(200))
    cover_letter = db.Column(db.Text)
    notes = db.Column(db.Text)

class SavedJob(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey('job.id'), nullable=False)
    date_saved = db.Column(db.DateTime, default=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
def index():
    """Landing page with featured jobs and platform overview"""
    recent_jobs = Job.query.filter_by(is_active=True).order_by(Job.date_posted.desc()).limit(6).all()
    stats = {
        'total_jobs': Job.query.filter_by(is_active=True).count(),
        'total_users': User.query.count(),
        'total_applications': JobApplication.query.count(),
        'success_rate': 85  # Placeholder
    }
    return render_template('index.html', jobs=recent_jobs, stats=stats)

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        
        # Validate input
        email = data.get('email')
        password = data.get('password')
        first_name = data.get('first_name')
        last_name = data.get('last_name')
        
        if User.query.filter_by(email=email).first():
            return jsonify({'error': 'Email already registered'}), 400
        
        # Create new user
        user = User(
            email=email,
            password_hash=generate_password_hash(password),
            first_name=first_name,
            last_name=last_name,
            phone=data.get('phone', ''),
            location=data.get('location', ''),
            skills=json.dumps(data.get('skills', [])),
            experience_years=int(data.get('experience_years', 0)),
            education_level=data.get('education_level', ''),
            industry_preference=data.get('industry_preference', ''),
            salary_expectation=int(data.get('salary_expectation', 0)) if data.get('salary_expectation') else None
        )
        
        db.session.add(user)
        db.session.commit()
        
        login_user(user)
        return jsonify({'success': True, 'redirect': url_for('dashboard')})
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        email = data.get('email')
        password = data.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return jsonify({'success': True, 'redirect': url_for('dashboard')})
        else:
            return jsonify({'error': 'Invalid email or password'}), 401
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    """User dashboard with personalized job recommendations"""
    # Get user's applications
    applications = JobApplication.query.filter_by(user_id=current_user.id).order_by(JobApplication.date_applied.desc()).limit(10).all()
    
    # Get saved jobs
    saved_jobs = SavedJob.query.filter_by(user_id=current_user.id).order_by(SavedJob.date_saved.desc()).limit(5).all()
    
    # Get recommended jobs (simple matching for now)
    user_skills = json.loads(current_user.skills) if current_user.skills else []
    recommended_jobs = Job.query.filter_by(is_active=True).limit(8).all()  # Placeholder
    
    return render_template('dashboard.html', 
                         applications=applications, 
                         saved_jobs=saved_jobs, 
                         recommended_jobs=recommended_jobs)

@app.route('/jobs')
def jobs():
    """Job search and listing page"""
    page = request.args.get('page', 1, type=int)
    search_query = request.args.get('q', '')
    location = request.args.get('location', '')
    industry = request.args.get('industry', '')
    job_type = request.args.get('job_type', '')
    
    # Build query
    query = Job.query.filter_by(is_active=True)
    
    if search_query:
        query = query.filter(Job.title.contains(search_query) | Job.description.contains(search_query))
    if location:
        query = query.filter(Job.location.contains(location))
    if industry:
        query = query.filter(Job.industry == industry)
    if job_type:
        query = query.filter(Job.job_type == job_type)
    
    jobs = query.order_by(Job.date_posted.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    # Get filter options
    industries = db.session.query(Job.industry).distinct().all()
    locations = db.session.query(Job.location).distinct().all()
    
    return render_template('jobs.html', 
                         jobs=jobs, 
                         industries=[i[0] for i in industries if i[0]], 
                         locations=[l[0] for l in locations if l[0]])

@app.route('/job/<int:job_id>')
def job_detail(job_id):
    """Individual job detail page"""
    job = Job.query.get_or_404(job_id)
    
    # Check if user has applied or saved
    has_applied = False
    is_saved = False
    
    if current_user.is_authenticated:
        has_applied = JobApplication.query.filter_by(user_id=current_user.id, job_id=job_id).first() is not None
        is_saved = SavedJob.query.filter_by(user_id=current_user.id, job_id=job_id).first() is not None
    
    # Get similar jobs
    similar_jobs = Job.query.filter(
        Job.industry == job.industry,
        Job.id != job_id,
        Job.is_active == True
    ).limit(4).all()
    
    return render_template('job_detail.html', 
                         job=job, 
                         has_applied=has_applied, 
                         is_saved=is_saved, 
                         similar_jobs=similar_jobs)

@app.route('/apply/<int:job_id>', methods=['POST'])
@login_required
def apply_job(job_id):
    """Apply for a job"""
    job = Job.query.get_or_404(job_id)
    
    # Check if already applied
    existing_application = JobApplication.query.filter_by(user_id=current_user.id, job_id=job_id).first()
    if existing_application:
        return jsonify({'error': 'You have already applied for this job'}), 400
    
    # Create application
    application = JobApplication(
        user_id=current_user.id,
        job_id=job_id,
        cover_letter=request.json.get('cover_letter', ''),
        notes=request.json.get('notes', '')
    )
    
    db.session.add(application)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Application submitted successfully'})

@app.route('/save_job/<int:job_id>', methods=['POST'])
@login_required
def save_job(job_id):
    """Save/unsave a job"""
    job = Job.query.get_or_404(job_id)
    
    saved_job = SavedJob.query.filter_by(user_id=current_user.id, job_id=job_id).first()
    
    if saved_job:
        # Unsave
        db.session.delete(saved_job)
        db.session.commit()
        return jsonify({'success': True, 'saved': False})
    else:
        # Save
        saved_job = SavedJob(user_id=current_user.id, job_id=job_id)
        db.session.add(saved_job)
        db.session.commit()
        return jsonify({'success': True, 'saved': True})

@app.route('/cv_builder')
@login_required
def cv_builder():
    """CV builder page"""
    return render_template('cv_builder.html')

@app.route('/comprehensive_cv_builder')
@login_required
def comprehensive_cv_builder():
    """Comprehensive CV builder page"""
    return render_template('comprehensive_cv_builder.html')

@app.route('/api/generate_comprehensive_cv', methods=['POST'])
@login_required
def api_generate_comprehensive_cv():
    """Generate comprehensive CV from form data"""
    try:
        cv_data = request.get_json()
        
        # Generate CV
        filepath = generate_comprehensive_cv(cv_data)
        
        return jsonify({
            'success': True,
            'message': 'CV generated successfully!',
            'filepath': filepath,
            'filename': os.path.basename(filepath)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/cover_letter')
@login_required
def cover_letter():
    return render_template('cover_letter.html')

@app.route('/nigerian_resume')
@login_required
def nigerian_resume():
    return render_template('nigerian_resume.html')

@app.route('/generate_cv', methods=['POST'])
@login_required
def generate_cv():
    """Generate CV using existing CV generator"""
    try:
        job_id = request.json.get('job_id')
        if job_id:
            job = Job.query.get(job_id)
            # Convert job to JobPosting format for existing function
            job_posting = JobPosting(
                title=job.title,
                company=job.company,
                location=job.location,
                description=job.description,
                requirements=job.requirements or "",
                url=job.source_url or "",
                source="naijacareer",
                fit_score=85  # Placeholder
            )
            cv_path = generate_cv_for_job(job_posting)
        else:
            cv_path = generate_master_cv()
        
        return jsonify({'success': True, 'cv_path': cv_path})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """User profile management"""
    if request.method == 'POST':
        # Handle profile update
        data = request.get_json()
        
        try:
            current_user.first_name = data.get('first_name', current_user.first_name)
            current_user.last_name = data.get('last_name', current_user.last_name)
            current_user.phone = data.get('phone', current_user.phone)
            current_user.location = data.get('location', current_user.location)
            current_user.skills = json.dumps(data.get('skills', []))
            current_user.experience_years = int(data.get('experience_years', current_user.experience_years or 0))
            current_user.education_level = data.get('education_level', current_user.education_level)
            current_user.industry_preference = data.get('industry_preference', current_user.industry_preference)
            
            salary = data.get('salary_expectation')
            if salary:
                current_user.salary_expectation = int(salary)
            
            db.session.commit()
            return jsonify({'success': True, 'message': 'Profile updated successfully'})
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'error': str(e)}), 500
    
    # GET request - render profile page
    return render_template('profile.html', user=current_user)

@app.route('/update_profile', methods=['POST'])
@login_required
def update_profile():
    """Update user profile"""
    data = request.get_json()
    
    current_user.first_name = data.get('first_name', current_user.first_name)
    current_user.last_name = data.get('last_name', current_user.last_name)
    current_user.phone = data.get('phone', current_user.phone)
    current_user.location = data.get('location', current_user.location)
    current_user.skills = json.dumps(data.get('skills', []))
    current_user.experience_years = int(data.get('experience_years', current_user.experience_years))
    current_user.education_level = data.get('education_level', current_user.education_level)
    current_user.industry_preference = data.get('industry_preference', current_user.industry_preference)
    current_user.salary_expectation = int(data.get('salary_expectation', 0)) if data.get('salary_expectation') else current_user.salary_expectation
    
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/jobs/search')
def api_job_search():
    """API endpoint for job search"""
    keywords = request.args.getlist('keywords')
    location = request.args.get('location', '')
    max_jobs = int(request.args.get('max_jobs', 20))
    
    # Use existing job discovery
    jobs = search_jobs(keywords, location, max_jobs)
    
    # Convert to JSON
    jobs_data = []
    for job in jobs:
        jobs_data.append({
            'title': job.title,
            'company': job.company,
            'location': job.location,
            'description': job.description[:200] + '...' if len(job.description) > 200 else job.description,
            'url': job.url,
            'source': job.source,
            'fit_score': job.fit_score
        })
    
    return jsonify({'jobs': jobs_data, 'total': len(jobs_data)})

@app.route('/admin')
@login_required
def admin():
    """Admin dashboard (placeholder)"""
    if current_user.email != 'admin@naijatalent.com':  # Simple admin check
        return redirect(url_for('dashboard'))
    
    stats = {
        'total_users': User.query.count(),
        'total_jobs': Job.query.count(),
        'total_applications': JobApplication.query.count(),
        'active_jobs': Job.query.filter_by(is_active=True).count()
    }
    
    return render_template('admin.html', stats=stats)

# AI Cover Letter API Endpoints
@app.route('/api/analyze_job_resume_match', methods=['POST'])
@login_required
def analyze_job_resume_match():
    """API endpoint for AI job-resume matching analysis"""
    try:
        data = request.get_json()
        job_description = data.get('job_description', '')
        resume_text = data.get('resume_text', '')
        
        if not job_description or not resume_text:
            return jsonify({'error': 'Job description and resume text are required'}), 400
        
        # Initialize AI analyzer
        generator = CoverLetterGenerator()
        match_analysis = generator.ai_analyzer.analyze_job_resume_match(
            job_description, resume_text
        )
        
        return jsonify({
            'success': True,
            'match_analysis': match_analysis
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate_ai_cover_letter', methods=['POST'])
@login_required
def generate_ai_cover_letter():
    """API endpoint for AI-enhanced cover letter generation"""
    try:
        data = request.get_json()
        job_description = data.get('job_description', '')
        resume_text = data.get('resume_text', '')
        company_name = data.get('company_name', '')
        job_title = data.get('job_title', '')
        
        if not job_description:
            return jsonify({'error': 'Job description is required'}), 400
        
        # Create a JobPosting object
        job_posting = JobPosting(
            title=job_title or 'Position',
            company=company_name or 'Company',
            location='Nigeria',
            description=job_description,
            url='',
            source='Manual',
            posted_date=datetime.now().strftime('%Y-%m-%d')
        )
        
        # Generate AI-enhanced cover letter
        generator = CoverLetterGenerator()
        result = generator.generate_ai_enhanced_cover_letter(
            job_posting, resume_text, output_format="docx"
        )
        
        return jsonify({
            'success': True,
            'cover_letter': {
                'opening': result['cover_letter_content'].opening_paragraph,
                'middle': result['cover_letter_content'].middle_paragraph,
                'closing': result['cover_letter_content'].closing_paragraph,
                'call_to_action': result['cover_letter_content'].call_to_action
            },
            'match_analysis': result['match_analysis'],
            'optimization_score': result['optimization_score']
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/get_cover_letter_suggestions', methods=['POST'])
@login_required
def get_cover_letter_suggestions():
    """API endpoint for AI-powered cover letter suggestions"""
    try:
        data = request.get_json()
        job_description = data.get('job_description', '')
        
        if not job_description:
            return jsonify({'error': 'Job description is required'}), 400
        
        # Initialize AI analyzer
        generator = CoverLetterGenerator()
        
        # Extract ATS keywords and recommendations
        ats_keywords = generator.ai_analyzer._extract_ats_keywords(job_description)
        
        # Generate basic recommendations
        recommendations = [
            "Use specific keywords from the job description",
            "Quantify your achievements with numbers and percentages",
            "Align your experience with the company's mission and values",
            "Highlight relevant skills that match the job requirements",
            "Keep the tone professional yet personable"
        ]
        
        return jsonify({
            'success': True,
            'ats_keywords': ats_keywords,
            'recommendations': recommendations,
            'suggested_structure': {
                'opening': 'Express interest and highlight top qualification',
                'middle': 'Connect your experience to job requirements',
                'closing': 'Show enthusiasm and request next steps'
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Nigerian Resume Builder API
@app.route('/api/generate_nigerian_resume', methods=['POST'])
@login_required
def generate_nigerian_resume():
    """Generate Nigerian-optimized resume"""
    try:
        from cv_generator import NigerianResumeBuilder
        
        data = request.get_json()
        job_description = data.get('job_description', '')
        resume_type = data.get('resume_type', 'professional')
        
        # Create job posting if provided
        job_posting = None
        if job_description:
            from job_discovery import JobPosting
            job_posting = JobPosting(
                title=data.get('job_title', 'Position'),
                company=data.get('company_name', 'Company'),
                location='Nigeria',
                description=job_description,
                url='',
                source='Manual',
                posted_date=datetime.now().strftime('%Y-%m-%d')
            )
        
        # Generate resume
        builder = NigerianResumeBuilder()
        result = builder.generate_nigerian_resume(job_posting, resume_type)
        
        return jsonify({
            'success': True,
            'resume_path': result['resume_path'],
            'ats_score': result['ats_optimization_score'],
            'compliance_score': result['nigerian_compliance_score'],
            'recommendations': result['recommendations']
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Interview Coach Routes
@app.route('/interview_coach')
@login_required
def interview_coach_page():
    """Interview coach landing page"""
    coach = InterviewCoach()
    user_sessions = coach.get_user_sessions(current_user.id)
    return render_template('interview_coach.html', sessions=user_sessions)

@app.route('/api/interview/start', methods=['POST'])
@login_required
def start_interview():
    """Start a new interview coaching session"""
    try:
        data = request.get_json()
        
        resume_text = data.get('resume_text', '')
        job_description = data.get('job_description', '')
        interview_type = data.get('interview_type', 'behavioral')
        interviewer_role = data.get('interviewer_role', 'Hiring Manager')
        num_questions = int(data.get('num_questions', 5))
        interview_mode = data.get('interview_mode', 'practice')
        
        # Validate inputs
        if not resume_text or not job_description:
            return jsonify({'error': 'Resume and job description are required'}), 400
        
        if num_questions < 1 or num_questions > 10:
            return jsonify({'error': 'Number of questions must be between 1 and 10'}), 400
        
        # Create session
        coach = InterviewCoach()
        session = coach.create_session(
            user_id=current_user.id,
            resume_text=resume_text,
            job_description=job_description,
            interview_type=interview_type,
            interviewer_role=interviewer_role,
            num_questions=num_questions,
            interview_mode=interview_mode
        )
        
        return jsonify({
            'success': True,
            'session_id': session.session_id,
            'message': f'Interview session started. You will be asked {num_questions} questions.'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/interview/<session_id>/next_question', methods=['GET'])
@login_required
def get_next_question(session_id):
    """Get the next interview question"""
    try:
        coach = InterviewCoach()
        session = coach.get_session(session_id)
        
        if not session or session.user_id != current_user.id:
            return jsonify({'error': 'Session not found or unauthorized'}), 404
        
        question = coach.get_next_question(session_id)
        
        if not question:
            return jsonify({
                'completed': True,
                'message': 'All questions completed'
            })
        
        return jsonify({
            'success': True,
            'question': question,
            'progress': {
                'current': session.current_question + 1,
                'total': session.num_questions
            },
            'interviewer_role': session.interviewer_role
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/interview/<session_id>/submit_response', methods=['POST'])
@login_required
def submit_interview_response(session_id):
    """Submit response to current question"""
    try:
        data = request.get_json()
        response_text = data.get('response_text', '')
        
        if not response_text:
            return jsonify({'error': 'Response text is required'}), 400
        
        coach = InterviewCoach()
        session = coach.get_session(session_id)
        
        if not session or session.user_id != current_user.id:
            return jsonify({'error': 'Session not found or unauthorized'}), 404
        
        result = coach.submit_response(session_id, response_text)
        
        return jsonify({
            'success': True,
            **result
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/interview/<session_id>/complete', methods=['POST'])
@login_required
def complete_interview(session_id):
    """Complete interview and get comprehensive feedback"""
    try:
        coach = InterviewCoach()
        session = coach.get_session(session_id)
        
        if not session or session.user_id != current_user.id:
            return jsonify({'error': 'Session not found or unauthorized'}), 404
        
        summary = coach.complete_interview(session_id)
        
        return jsonify({
            'success': True,
            'summary': summary
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/interview/<session_id>/summary', methods=['GET'])
@login_required
def get_interview_summary(session_id):
    """Get summary of completed interview"""
    try:
        coach = InterviewCoach()
        session = coach.get_session(session_id)
        
        if not session or session.user_id != current_user.id:
            return jsonify({'error': 'Session not found or unauthorized'}), 404
        
        if session.status != 'completed':
            return jsonify({'error': 'Interview not yet completed'}), 400
        
        summary = coach._generate_interview_summary(session)
        
        return jsonify({
            'success': True,
            'summary': summary
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/interview/sessions', methods=['GET'])
@login_required
def get_user_interview_sessions():
    """Get all interview sessions for current user"""
    try:
        coach = InterviewCoach()
        sessions = coach.get_user_sessions(current_user.id)
        
        return jsonify({
            'success': True,
            'sessions': sessions
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('500.html'), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        # Create admin user if doesn't exist
        admin_user = User.query.filter_by(email='admin@naijatalent.com').first()
        if not admin_user:
            admin_user = User(
                email='admin@naijatalent.com',
                password_hash=generate_password_hash('admin123'),
                first_name='Admin',
                last_name='User',
                is_premium=True
            )
            db.session.add(admin_user)
            db.session.commit()
    
    app.run(debug=True, host='0.0.0.0', port=5000)
