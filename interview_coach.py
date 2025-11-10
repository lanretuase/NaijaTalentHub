"""
Interview Coach Module - AI-Powered Interview Practice System
Provides personalized interview coaching with STAR method feedback
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
import random


@dataclass
class InterviewSession:
    """Represents an interview coaching session"""
    session_id: str
    user_id: int
    resume_text: str
    job_description: str
    interview_type: str  # behavioral, technical, case_study, etc.
    interviewer_role: str
    num_questions: int
    interview_mode: str  # practice or mock
    current_question: int
    questions: List[Dict]
    responses: List[Dict]
    feedback: List[Dict]
    status: str  # setup, in_progress, completed
    created_at: str
    completed_at: Optional[str] = None


class InterviewCoach:
    """
    AI-powered interview coach that conducts practice and mock interviews
    with personalized feedback using best practices like STAR method
    """
    
    def __init__(self):
        self.sessions_dir = "Data/interview_sessions"
        os.makedirs(self.sessions_dir, exist_ok=True)
        
        # Question banks by type
        self.question_banks = self._initialize_question_banks()
        
    def _initialize_question_banks(self) -> Dict[str, List[Dict]]:
        """Initialize comprehensive question banks for different interview types"""
        return {
            "behavioral": [
                {
                    "question": "Tell me about a time when you had to work under pressure to meet a tight deadline.",
                    "focus_areas": ["time management", "stress handling", "prioritization"],
                    "star_components": ["Situation", "Task", "Action", "Result"]
                },
                {
                    "question": "Describe a situation where you had to resolve a conflict with a team member.",
                    "focus_areas": ["conflict resolution", "communication", "teamwork"],
                    "star_components": ["Situation", "Task", "Action", "Result"]
                },
                {
                    "question": "Give me an example of a time when you demonstrated leadership skills.",
                    "focus_areas": ["leadership", "initiative", "influence"],
                    "star_components": ["Situation", "Task", "Action", "Result"]
                },
                {
                    "question": "Tell me about a project where you had to learn something new quickly.",
                    "focus_areas": ["learning agility", "adaptability", "problem-solving"],
                    "star_components": ["Situation", "Task", "Action", "Result"]
                },
                {
                    "question": "Describe a time when you failed and what you learned from it.",
                    "focus_areas": ["resilience", "self-awareness", "growth mindset"],
                    "star_components": ["Situation", "Task", "Action", "Result"]
                },
                {
                    "question": "Tell me about a time when you had to persuade someone to see things your way.",
                    "focus_areas": ["persuasion", "communication", "influence"],
                    "star_components": ["Situation", "Task", "Action", "Result"]
                },
                {
                    "question": "Give an example of when you went above and beyond your job responsibilities.",
                    "focus_areas": ["initiative", "dedication", "impact"],
                    "star_components": ["Situation", "Task", "Action", "Result"]
                },
                {
                    "question": "Describe a situation where you had to make a difficult decision with limited information.",
                    "focus_areas": ["decision-making", "critical thinking", "risk assessment"],
                    "star_components": ["Situation", "Task", "Action", "Result"]
                }
            ],
            "technical": [
                {
                    "question": "Walk me through your approach to solving a complex technical problem.",
                    "focus_areas": ["problem-solving", "technical knowledge", "methodology"],
                    "evaluation_criteria": ["clarity", "depth", "practical application"]
                },
                {
                    "question": "Explain a technical concept you're familiar with to someone non-technical.",
                    "focus_areas": ["communication", "technical knowledge", "simplification"],
                    "evaluation_criteria": ["clarity", "accuracy", "relatability"]
                },
                {
                    "question": "Describe your experience with [relevant technology from job description].",
                    "focus_areas": ["technical expertise", "hands-on experience", "project examples"],
                    "evaluation_criteria": ["depth", "relevance", "practical examples"]
                },
                {
                    "question": "How do you stay updated with the latest developments in your field?",
                    "focus_areas": ["continuous learning", "industry awareness", "professional development"],
                    "evaluation_criteria": ["specific resources", "application", "commitment"]
                },
                {
                    "question": "Tell me about a time when you had to debug a particularly challenging issue.",
                    "focus_areas": ["troubleshooting", "persistence", "analytical thinking"],
                    "evaluation_criteria": ["methodology", "tools used", "outcome"]
                }
            ],
            "case_study": [
                {
                    "question": "How would you approach entering a new market for our product/service?",
                    "focus_areas": ["strategic thinking", "market analysis", "business acumen"],
                    "evaluation_criteria": ["structure", "creativity", "feasibility"]
                },
                {
                    "question": "If you noticed a decline in customer satisfaction, what steps would you take?",
                    "focus_areas": ["problem-solving", "customer focus", "data analysis"],
                    "evaluation_criteria": ["systematic approach", "prioritization", "actionability"]
                },
                {
                    "question": "Design a solution to improve team productivity by 20%.",
                    "focus_areas": ["innovation", "process improvement", "measurement"],
                    "evaluation_criteria": ["creativity", "practicality", "metrics"]
                }
            ],
            "situational": [
                {
                    "question": "What would you do if you disagreed with your manager's decision?",
                    "focus_areas": ["communication", "professionalism", "problem-solving"],
                    "evaluation_criteria": ["diplomacy", "reasoning", "respect"]
                },
                {
                    "question": "How would you handle a situation where a colleague isn't pulling their weight?",
                    "focus_areas": ["teamwork", "conflict resolution", "leadership"],
                    "evaluation_criteria": ["approach", "empathy", "effectiveness"]
                },
                {
                    "question": "If given multiple high-priority tasks, how would you decide what to work on first?",
                    "focus_areas": ["prioritization", "time management", "decision-making"],
                    "evaluation_criteria": ["criteria used", "communication", "flexibility"]
                }
            ],
            "company_culture": [
                {
                    "question": "Why do you want to work for our company?",
                    "focus_areas": ["company research", "alignment", "motivation"],
                    "evaluation_criteria": ["specificity", "authenticity", "enthusiasm"]
                },
                {
                    "question": "How do you align with our company values?",
                    "focus_areas": ["cultural fit", "self-awareness", "values alignment"],
                    "evaluation_criteria": ["specific examples", "authenticity", "relevance"]
                },
                {
                    "question": "Where do you see yourself in 5 years?",
                    "focus_areas": ["career goals", "ambition", "company fit"],
                    "evaluation_criteria": ["realism", "alignment", "growth mindset"]
                }
            ]
        }
    
    def create_session(self, user_id: int, resume_text: str, job_description: str,
                      interview_type: str, interviewer_role: str, num_questions: int,
                      interview_mode: str) -> InterviewSession:
        """Create a new interview coaching session"""
        session_id = f"session_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Generate personalized questions
        questions = self._generate_questions(
            interview_type, job_description, resume_text, num_questions
        )
        
        session = InterviewSession(
            session_id=session_id,
            user_id=user_id,
            resume_text=resume_text,
            job_description=job_description,
            interview_type=interview_type,
            interviewer_role=interviewer_role,
            num_questions=num_questions,
            interview_mode=interview_mode,
            current_question=0,
            questions=questions,
            responses=[],
            feedback=[],
            status="in_progress",
            created_at=datetime.now().isoformat()
        )
        
        self._save_session(session)
        return session
    
    def _generate_questions(self, interview_type: str, job_description: str,
                           resume_text: str, num_questions: int) -> List[Dict]:
        """Generate personalized questions based on job and resume"""
        questions = []
        
        # Get questions from the appropriate bank
        question_bank = self.question_banks.get(interview_type, self.question_banks["behavioral"])
        
        # Select random questions (can be enhanced with AI to personalize)
        selected_questions = random.sample(
            question_bank, 
            min(num_questions, len(question_bank))
        )
        
        # Add context-specific questions if needed
        for i, q in enumerate(selected_questions):
            question_data = {
                "question_number": i + 1,
                "question_text": q["question"],
                "focus_areas": q["focus_areas"],
                "asked_at": None,
                "answered_at": None
            }
            
            # Add STAR components for behavioral questions
            if "star_components" in q:
                question_data["star_components"] = q["star_components"]
            
            # Add evaluation criteria for other types
            if "evaluation_criteria" in q:
                question_data["evaluation_criteria"] = q["evaluation_criteria"]
            
            questions.append(question_data)
        
        return questions
    
    def get_next_question(self, session_id: str) -> Optional[Dict]:
        """Get the next question in the interview"""
        session = self._load_session(session_id)
        
        if not session or session.current_question >= len(session.questions):
            return None
        
        question = session.questions[session.current_question]
        question["asked_at"] = datetime.now().isoformat()
        
        # Update session
        session.questions[session.current_question] = question
        self._save_session(session)
        
        return question
    
    def submit_response(self, session_id: str, response_text: str) -> Dict:
        """Submit a response to the current question"""
        session = self._load_session(session_id)
        
        if not session:
            return {"error": "Session not found"}
        
        current_q = session.questions[session.current_question]
        
        # Record response
        response_data = {
            "question_number": current_q["question_number"],
            "question_text": current_q["question_text"],
            "response_text": response_text,
            "answered_at": datetime.now().isoformat(),
            "word_count": len(response_text.split())
        }
        
        session.responses.append(response_data)
        
        # Generate feedback for practice mode
        if session.interview_mode == "practice":
            feedback = self._generate_feedback(
                current_q, response_text, session.interview_type
            )
            session.feedback.append(feedback)
            
            # Update session and return feedback
            session.current_question += 1
            self._save_session(session)
            
            return {
                "feedback": feedback,
                "has_more_questions": session.current_question < len(session.questions)
            }
        else:
            # Mock mode - just move to next question
            session.current_question += 1
            self._save_session(session)
            
            return {
                "has_more_questions": session.current_question < len(session.questions)
            }
    
    def _generate_feedback(self, question: Dict, response: str, 
                          interview_type: str) -> Dict:
        """Generate detailed feedback for a response"""
        feedback = {
            "question_number": question["question_number"],
            "timestamp": datetime.now().isoformat(),
            "strengths": [],
            "improvements": [],
            "score": 0,
            "score_rationale": "",
            "reframed_example": None
        }
        
        word_count = len(response.split())
        response_lower = response.lower()
        
        # Analyze response structure
        if interview_type == "behavioral":
            feedback = self._analyze_star_response(question, response, word_count)
        elif interview_type == "technical":
            feedback = self._analyze_technical_response(question, response, word_count)
        else:
            feedback = self._analyze_general_response(question, response, word_count)
        
        return feedback
    
    def _analyze_star_response(self, question: Dict, response: str, 
                               word_count: int) -> Dict:
        """Analyze behavioral response using STAR method"""
        response_lower = response.lower()
        
        # Check for STAR components
        has_situation = any(word in response_lower for word in ["situation", "when", "at", "during"])
        has_task = any(word in response_lower for word in ["task", "needed to", "had to", "responsible"])
        has_action = any(word in response_lower for word in ["i", "implemented", "developed", "created", "led"])
        has_result = any(word in response_lower for word in ["result", "achieved", "increased", "decreased", "improved", "%"])
        
        star_score = sum([has_situation, has_task, has_action, has_result])
        
        strengths = []
        improvements = []
        
        # Length analysis
        if word_count >= 150:
            strengths.append("Good detail level - comprehensive response")
        elif word_count < 80:
            improvements.append("Response is too brief - aim for 120-200 words to fully demonstrate STAR method")
        
        # STAR component analysis
        if has_situation:
            strengths.append("Clear situation/context provided")
        else:
            improvements.append("Missing clear situation/context - start by setting the scene")
        
        if has_task:
            strengths.append("Task/challenge clearly identified")
        else:
            improvements.append("Clarify the specific task or challenge you faced")
        
        if has_action:
            strengths.append("Actions taken are described")
        else:
            improvements.append("Need more detail on specific actions YOU took (use 'I' statements)")
        
        if has_result:
            strengths.append("Results/outcomes mentioned")
        else:
            improvements.append("Add quantifiable results - use numbers, percentages, or specific outcomes")
        
        # Calculate score
        base_score = (star_score / 4) * 10
        length_modifier = min(word_count / 150, 1.0)
        final_score = round(base_score * length_modifier, 1)
        
        # Generate reframed example
        reframed = self._generate_star_example(question["question_text"])
        
        return {
            "question_number": question["question_number"],
            "timestamp": datetime.now().isoformat(),
            "strengths": strengths,
            "improvements": improvements,
            "score": final_score,
            "score_rationale": f"Score based on STAR completeness ({star_score}/4 components) and response depth. " +
                             ("Strong use of STAR method." if star_score >= 3 else "Consider incorporating all STAR components."),
            "reframed_example": reframed,
            "star_analysis": {
                "situation": "Present" if has_situation else "Missing",
                "task": "Present" if has_task else "Missing",
                "action": "Present" if has_action else "Missing",
                "result": "Present" if has_result else "Missing"
            }
        }
    
    def _analyze_technical_response(self, question: Dict, response: str,
                                    word_count: int) -> Dict:
        """Analyze technical interview response"""
        response_lower = response.lower()
        
        strengths = []
        improvements = []
        
        # Check for technical depth
        has_specific_terms = len([w for w in response.split() if len(w) > 8]) > 5
        has_examples = any(word in response_lower for word in ["example", "instance", "such as", "like"])
        has_process = any(word in response_lower for word in ["first", "then", "next", "finally", "process"])
        
        if has_specific_terms:
            strengths.append("Good use of technical terminology")
        else:
            improvements.append("Include more specific technical terms and concepts")
        
        if has_examples:
            strengths.append("Concrete examples provided")
        else:
            improvements.append("Add specific examples from your experience")
        
        if has_process:
            strengths.append("Clear methodology/process described")
        else:
            improvements.append("Explain your step-by-step approach or methodology")
        
        if word_count >= 100:
            strengths.append("Sufficient technical depth")
        else:
            improvements.append("Provide more technical detail and depth")
        
        score = min(10, (len(strengths) / 4) * 10 + (word_count / 150) * 3)
        
        return {
            "question_number": question["question_number"],
            "timestamp": datetime.now().isoformat(),
            "strengths": strengths,
            "improvements": improvements,
            "score": round(score, 1),
            "score_rationale": f"Technical responses should demonstrate depth, clarity, and practical application. " +
                             ("Good technical communication." if score >= 7 else "Consider adding more technical detail."),
            "reframed_example": "Consider structuring as: Overview → Technical approach → Specific tools/methods → Outcome/learning"
        }
    
    def _analyze_general_response(self, question: Dict, response: str,
                                  word_count: int) -> Dict:
        """Analyze general interview response"""
        strengths = []
        improvements = []
        
        if word_count >= 80:
            strengths.append("Adequate response length")
        else:
            improvements.append("Expand your response with more detail")
        
        if any(word in response.lower() for word in ["because", "therefore", "so", "as a result"]):
            strengths.append("Good use of reasoning and logic")
        
        if any(word in response.lower() for word in ["i", "my", "me"]):
            strengths.append("Personal ownership demonstrated")
        else:
            improvements.append("Use more 'I' statements to show personal contribution")
        
        score = min(10, (len(strengths) / 3) * 10)
        
        return {
            "question_number": question["question_number"],
            "timestamp": datetime.now().isoformat(),
            "strengths": strengths if strengths else ["Response received"],
            "improvements": improvements if improvements else ["Consider providing more specific examples"],
            "score": round(max(score, 5.0), 1),
            "score_rationale": "Response evaluated on clarity, specificity, and relevance to the question.",
            "reframed_example": None
        }
    
    def _generate_star_example(self, question: str) -> str:
        """Generate a STAR method example structure"""
        return """
Example STAR Structure:

**Situation**: "In my previous role at [Company], we faced [specific challenge]..."

**Task**: "I was responsible for [specific responsibility/goal]..."

**Action**: "I took the following steps: First, I [action 1]. Then, I [action 2]. Finally, I [action 3]..."

**Result**: "As a result, we achieved [quantifiable outcome], which led to [impact]. This taught me [learning]."

Remember: Use specific numbers, percentages, and concrete outcomes whenever possible.
"""
    
    def complete_interview(self, session_id: str) -> Dict:
        """Complete the interview and generate final summary"""
        session = self._load_session(session_id)
        
        if not session:
            return {"error": "Session not found"}
        
        session.status = "completed"
        session.completed_at = datetime.now().isoformat()
        
        # Generate comprehensive feedback for mock mode
        if session.interview_mode == "mock":
            for i, response in enumerate(session.responses):
                question = session.questions[i]
                feedback = self._generate_feedback(
                    question, response["response_text"], session.interview_type
                )
                session.feedback.append(feedback)
        
        # Generate overall summary
        summary = self._generate_interview_summary(session)
        
        self._save_session(session)
        
        return summary
    
    def _generate_interview_summary(self, session: InterviewSession) -> Dict:
        """Generate comprehensive interview summary with overall feedback"""
        total_score = sum(f["score"] for f in session.feedback) / len(session.feedback) if session.feedback else 0
        
        # Analyze overall performance
        all_strengths = []
        all_improvements = []
        
        for feedback in session.feedback:
            all_strengths.extend(feedback["strengths"])
            all_improvements.extend(feedback["improvements"])
        
        # Identify patterns
        strength_patterns = self._identify_patterns(all_strengths)
        improvement_patterns = self._identify_patterns(all_improvements)
        
        summary = {
            "session_id": session.session_id,
            "interview_type": session.interview_type,
            "interview_mode": session.interview_mode,
            "total_questions": session.num_questions,
            "questions_answered": len(session.responses),
            "average_score": round(total_score, 1),
            "performance_level": self._get_performance_level(total_score),
            "overall_strengths": strength_patterns[:5],
            "overall_improvements": improvement_patterns[:5],
            "detailed_feedback": session.feedback,
            "key_recommendations": self._generate_recommendations(
                total_score, session.interview_type, improvement_patterns
            ),
            "next_steps": self._generate_next_steps(total_score, session.interview_type)
        }
        
        return summary
    
    def _identify_patterns(self, items: List[str]) -> List[str]:
        """Identify common patterns in feedback"""
        # Count frequency of similar feedback
        pattern_counts = {}
        for item in items:
            # Simple pattern matching (can be enhanced)
            key_words = item.lower().split()[:3]
            key = " ".join(key_words)
            pattern_counts[key] = pattern_counts.get(key, 0) + 1
        
        # Return most common patterns
        sorted_patterns = sorted(pattern_counts.items(), key=lambda x: x[1], reverse=True)
        return [item for item in items if any(p[0] in item.lower() for p in sorted_patterns[:5])]
    
    def _get_performance_level(self, score: float) -> str:
        """Get performance level based on average score"""
        if score >= 8.5:
            return "Excellent"
        elif score >= 7.0:
            return "Good"
        elif score >= 5.5:
            return "Fair"
        else:
            return "Needs Improvement"
    
    def _generate_recommendations(self, score: float, interview_type: str,
                                 improvement_patterns: List[str]) -> List[str]:
        """Generate personalized recommendations"""
        recommendations = []
        
        if interview_type == "behavioral":
            if score < 7.0:
                recommendations.append("Practice structuring responses using the STAR method consistently")
                recommendations.append("Prepare 5-7 strong examples from your experience that demonstrate key competencies")
            recommendations.append("Quantify your achievements with specific numbers and percentages")
            recommendations.append("Practice your stories out loud to improve delivery and confidence")
        
        elif interview_type == "technical":
            if score < 7.0:
                recommendations.append("Deepen your technical knowledge in areas mentioned in the job description")
            recommendations.append("Practice explaining complex concepts in simple terms")
            recommendations.append("Prepare specific examples of projects where you applied technical skills")
        
        # Add pattern-based recommendations
        if any("brief" in p.lower() for p in improvement_patterns):
            recommendations.append("Expand your responses to 120-200 words for optimal detail")
        
        if any("example" in p.lower() for p in improvement_patterns):
            recommendations.append("Always include concrete examples from your experience")
        
        return recommendations[:6]
    
    def _generate_next_steps(self, score: float, interview_type: str) -> List[str]:
        """Generate actionable next steps"""
        next_steps = [
            "Review the detailed feedback for each question",
            "Practice reframing your responses using the provided examples",
            f"Schedule another {interview_type} interview practice session",
            "Research the company and role more thoroughly",
            "Prepare questions to ask the interviewer"
        ]
        
        if score < 6.0:
            next_steps.insert(0, "Focus on mastering the STAR method before your next practice session")
        
        return next_steps
    
    def get_session(self, session_id: str) -> Optional[InterviewSession]:
        """Retrieve a session by ID"""
        return self._load_session(session_id)
    
    def get_user_sessions(self, user_id: int) -> List[Dict]:
        """Get all sessions for a user"""
        sessions = []
        
        for filename in os.listdir(self.sessions_dir):
            if filename.startswith(f"session_{user_id}_") and filename.endswith(".json"):
                session = self._load_session(filename.replace(".json", ""))
                if session:
                    sessions.append({
                        "session_id": session.session_id,
                        "interview_type": session.interview_type,
                        "status": session.status,
                        "created_at": session.created_at,
                        "num_questions": session.num_questions,
                        "interview_mode": session.interview_mode
                    })
        
        return sorted(sessions, key=lambda x: x["created_at"], reverse=True)
    
    def _save_session(self, session: InterviewSession):
        """Save session to file"""
        filepath = os.path.join(self.sessions_dir, f"{session.session_id}.json")
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(asdict(session), f, indent=2, ensure_ascii=False)
    
    def _load_session(self, session_id: str) -> Optional[InterviewSession]:
        """Load session from file"""
        filepath = os.path.join(self.sessions_dir, f"{session_id}.json")
        
        if not os.path.exists(filepath):
            return None
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return InterviewSession(**data)
        except Exception as e:
            print(f"Error loading session: {e}")
            return None


# Convenience function for quick access
def get_interview_coach() -> InterviewCoach:
    """Get interview coach instance"""
    return InterviewCoach()
