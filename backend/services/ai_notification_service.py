import asyncio
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict, Optional
import os
from dotenv import load_dotenv

import openai
from datetime import datetime, timedelta

import json
import logging

# Load environment variables
load_dotenv("../.env")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AIJobMatcher:
    """
    AI-powered job matching service that analyzes job requirements
    and matches them with job seeker profiles
    """
    
    def __init__(self):
        self.openai_client = None
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            try:
                self.openai_client = openai.OpenAI(api_key=api_key)
                logger.info("OpenAI client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI client: {e}")
        else:
            logger.warning("OpenAI API key not found - using fallback matching")
    
    async def analyze_job_requirements(self, job_posting: Dict) -> Dict:
        """
        Analyze job posting requirements using AI to extract key skills and requirements
        """
        if not self.openai_client:
            return self._fallback_job_analysis(job_posting)
        
        try:
            # Prepare the analysis prompt
            analysis_prompt = f"""
            Analyze this job posting and extract key information for matching candidates:
            
            JOB TITLE: {job_posting.get('title', 'Unknown')}
            COMPANY: {job_posting.get('company', 'Unknown')}
            DESCRIPTION: {job_posting.get('description', '')[:2000]}
            REQUIREMENTS: {job_posting.get('requirements', '')}
            
            Please provide a structured analysis in JSON format:
            {{
                "required_skills": ["list", "of", "required", "skills"],
                "preferred_skills": ["list", "of", "preferred", "skills"],
                "experience_level": "entry/mid/senior/executive",
                "job_category": "software_engineering/marketing/sales/etc",
                "key_requirements": ["list", "of", "key", "requirements"],
                "salary_range": "estimated_salary_range",
                "remote_friendly": true/false,
                "urgency_level": "low/medium/high"
            }}
            """
            
            # Call OpenAI for analysis
            response = await asyncio.to_thread(
                self.openai_client.chat.completions.create,
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an expert job analyst. Provide accurate, structured analysis in JSON format only."},
                    {"role": "user", "content": analysis_prompt}
                ],
                temperature=0.1,
                max_tokens=800
            )
            
            analysis_text = response.choices[0].message.content.strip()
            
            # Parse the response
            try:
                # Clean the response to extract JSON
                if "```json" in analysis_text:
                    json_start = analysis_text.find("```json") + 7
                    json_end = analysis_text.find("```", json_start)
                    if json_end != -1:
                        analysis_text = analysis_text[json_start:json_end].strip()
                elif "```" in analysis_text:
                    json_start = analysis_text.find("```") + 3
                    json_end = analysis_text.find("```", json_start)
                    if json_end != -1:
                        analysis_text = analysis_text[json_start:json_end].strip()
                
                analysis = json.loads(analysis_text)
                return analysis
                
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse OpenAI response as JSON: {e}")
                return self._fallback_job_analysis(job_posting)
                
        except Exception as e:
            logger.error(f"Error in AI job analysis: {e}")
            return self._fallback_job_analysis(job_posting)
    
    def _fallback_job_analysis(self, job_posting: Dict) -> Dict:
        """
        Fallback job analysis when AI is not available
        """
        description = job_posting.get('description', '').lower()
        requirements = job_posting.get('requirements', '').lower()
        
        # Extract skills from description and requirements
        all_text = f"{description} {requirements}"
        
        # Common tech skills
        tech_skills = [
            'python', 'javascript', 'react', 'node.js', 'aws', 'docker', 'kubernetes',
            'machine learning', 'ai', 'data science', 'sql', 'mongodb', 'postgresql',
            'java', 'c++', 'c#', 'php', 'ruby', 'go', 'rust', 'swift', 'kotlin'
        ]
        
        # Common soft skills
        soft_skills = [
            'leadership', 'communication', 'teamwork', 'problem solving', 'analytical',
            'project management', 'agile', 'scrum', 'customer service', 'sales'
        ]
        
        # Find matching skills
        required_skills = []
        for skill in tech_skills + soft_skills:
            if skill in all_text:
                required_skills.append(skill)
        
        # Determine experience level
        experience_level = "mid"
        if any(word in all_text for word in ['senior', 'lead', 'principal', 'architect']):
            experience_level = "senior"
        elif any(word in all_text for word in ['entry', 'junior', 'graduate', 'intern']):
            experience_level = "entry"
        
        # Determine job category
        job_category = "other"
        if any(word in all_text for word in ['software', 'developer', 'engineer', 'programming']):
            job_category = "software_engineering"
        elif any(word in all_text for word in ['marketing', 'brand', 'advertising']):
            job_category = "marketing"
        elif any(word in all_text for word in ['sales', 'business development']):
            job_category = "sales"
        
        return {
            "required_skills": required_skills[:10],  # Limit to top 10
            "preferred_skills": [],
            "experience_level": experience_level,
            "job_category": job_category,
            "key_requirements": [],
            "salary_range": "competitive",
            "remote_friendly": "remote" in all_text or "work from home" in all_text,
            "urgency_level": "medium"
        }
    
    async def calculate_match_score(self, job_analysis: Dict, job_seeker_profile: Dict) -> float:
        """
        Calculate match score between job and job seeker profile
        """
        try:
            if not self.openai_client:
                return self._fallback_match_score(job_analysis, job_seeker_profile)
            
            # Prepare the matching prompt
            matching_prompt = f"""
            Calculate a match score (0-100) between this job and candidate profile:
            
            JOB ANALYSIS:
            {json.dumps(job_analysis, indent=2)}
            
            CANDIDATE PROFILE:
            - Current Role: {job_seeker_profile.get('current_role', 'Unknown')}
            - Years Experience: {job_seeker_profile.get('years_experience', 'Unknown')}
            - Skills: {job_seeker_profile.get('skills', 'Unknown')}
            - Desired Salary: {job_seeker_profile.get('desired_salary', 'Unknown')}
            - Preferred Location: {job_seeker_profile.get('preferred_location', 'Unknown')}
            
            Consider:
            1. Skill match (40% weight)
            2. Experience level compatibility (25% weight)
            3. Salary expectations alignment (20% weight)
            4. Location preferences (15% weight)
            
            Return only the JSON response:
            {{
                "match_score": <0-100>,
                "skill_match_percentage": <0-100>,
                "experience_match": "low/medium/high",
                "salary_alignment": "low/medium/high",
                "location_match": true/false,
                "reasoning": "brief explanation of the score"
            }}
            """
            
            # Call OpenAI for matching
            response = await asyncio.to_thread(
                self.openai_client.chat.completions.create,
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an expert job matching specialist. Provide accurate match scores in JSON format only."},
                    {"role": "user", "content": matching_prompt}
                ],
                temperature=0.1,
                max_tokens=600
            )
            
            matching_text = response.choices[0].message.content.strip()
            
            try:
                # Clean the response to extract JSON
                if "```json" in matching_text:
                    json_start = matching_text.find("```json") + 7
                    json_end = matching_text.find("```", json_start)
                    if json_end != -1:
                        matching_text = matching_text[json_start:json_end].strip()
                elif "```" in matching_text:
                    json_start = matching_text.find("```") + 3
                    json_end = matching_text.find("```", json_start)
                    if json_end != -1:
                        matching_text = matching_text[json_start:json_end].strip()
                
                matching_result = json.loads(matching_text)
                return matching_result.get("match_score", 50.0)
                
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse OpenAI matching response: {e}")
                return self._fallback_match_score(job_analysis, job_seeker_profile)
                
        except Exception as e:
            logger.error(f"Error in AI match calculation: {e}")
            return self._fallback_match_score(job_analysis, job_seeker_profile)
    
    def _fallback_match_score(self, job_analysis: Dict, job_seeker_profile: Dict) -> float:
        """
        Fallback match score calculation when AI is not available
        """
        score = 50.0  # Base score
        
        # Skill matching (40% weight)
        job_skills = set(skill.lower() for skill in job_analysis.get('required_skills', []))
        candidate_skills = set(skill.lower().strip() for skill in job_seeker_profile.get('skills', '').split(','))
        
        if job_skills and candidate_skills:
            skill_overlap = len(job_skills.intersection(candidate_skills))
            skill_match_percentage = (skill_overlap / len(job_skills)) * 100
            score += (skill_match_percentage - 50) * 0.4
        
        # Experience matching (25% weight)
        job_experience = job_analysis.get('experience_level', 'mid')
        candidate_experience = job_seeker_profile.get('years_experience', '')
        
        if 'senior' in job_experience and '5+' in candidate_experience:
            score += 25
        elif 'mid' in job_experience and ('3-5' in candidate_experience or '5+' in candidate_experience):
            score += 20
        elif 'entry' in job_experience and ('0-2' in candidate_experience or '3-5' in candidate_experience):
            score += 20
        
        # Location matching (15% weight)
        job_location = job_analysis.get('location', '').lower()
        candidate_location = job_seeker_profile.get('preferred_location', '').lower()
        
        if candidate_location and any(loc in job_location for loc in candidate_location.split(',')):
            score += 15
        
        # Ensure score is within 0-100 range
        return max(0, min(100, score))

class EmailNotificationService:
    """
    Service for sending personalized job notification emails
    """
    
    def __init__(self):
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_username = os.getenv("SMTP_USERNAME")
        self.smtp_password = os.getenv("SMTP_PASSWORD")
        self.from_email = os.getenv("FROM_EMAIL", "noreply@jobfinderai.com")
        
        if not all([self.smtp_username, self.smtp_password]):
            logger.warning("SMTP credentials not configured - email notifications disabled")
    
    async def send_job_notification(
        self, 
        job_seeker_email: str, 
        job_seeker_name: str, 
        job_posting: Dict, 
        match_score: float,
        job_analysis: Dict
    ) -> bool:
        """
        Send personalized job notification email to job seeker
        """
        if not all([self.smtp_username, self.smtp_password]):
            logger.warning("Cannot send email - SMTP not configured")
            return False
        
        try:
            # Create email content
            subject = f"🎯 New Job Match: {job_posting.get('title', 'Position')} at {job_posting.get('company', 'Company')}"
            
            # Generate personalized email content
            email_content = self._generate_email_content(
                job_seeker_name, 
                job_posting, 
                match_score, 
                job_analysis
            )
            
            # Create email message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.from_email
            msg['To'] = job_seeker_email
            
            # Add HTML content
            html_part = MIMEText(email_content, 'html')
            msg.attach(html_part)
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"Job notification email sent to {job_seeker_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email notification: {e}")
            return False
    
    def _generate_email_content(
        self, 
        job_seeker_name: str, 
        job_posting: Dict, 
        match_score: float,
        job_analysis: Dict
    ) -> str:
        """
        Generate personalized HTML email content
        """
        # Color coding for match score
        if match_score >= 80:
            score_color = "#10B981"  # Green
            score_label = "Excellent Match"
        elif match_score >= 60:
            score_color = "#F59E0B"  # Yellow
            score_label = "Good Match"
        else:
            score_color = "#EF4444"  # Red
            score_label = "Potential Match"
        
        # Extract key information
        job_title = job_posting.get('title', 'Position')
        company = job_posting.get('company', 'Company')
        location = job_posting.get('location', 'Location')
        salary = job_posting.get('salary', 'Competitive')
        job_type = job_posting.get('type', 'Full-time')
        
        # Generate skills list
        required_skills = job_analysis.get('required_skills', [])
        skills_html = ""
        if required_skills:
            skills_html = "<h4>Key Skills Required:</h4><ul>"
            for skill in required_skills[:5]:  # Show top 5 skills
                skills_html += f"<li>{skill}</li>"
            skills_html += "</ul>"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>New Job Match</title>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
                .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
                .match-score {{ text-align: center; margin: 20px 0; }}
                .score-circle {{ display: inline-block; width: 80px; height: 80px; border-radius: 50%; background: {score_color}; color: white; text-align: center; line-height: 80px; font-size: 24px; font-weight: bold; }}
                .job-details {{ background: white; padding: 20px; border-radius: 8px; margin: 20px 0; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
                .cta-button {{ display: inline-block; background: #10B981; color: white; padding: 15px 30px; text-decoration: none; border-radius: 5px; font-weight: bold; margin: 20px 0; }}
                .footer {{ text-align: center; margin-top: 30px; color: #666; font-size: 14px; }}
                .skill-tag {{ display: inline-block; background: #E5E7EB; color: #374151; padding: 4px 8px; border-radius: 4px; margin: 2px; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🎯 New Job Match Found!</h1>
                    <p>Hi {job_seeker_name}, we found a great opportunity for you!</p>
                </div>
                
                <div class="content">
                    <div class="match-score">
                        <div class="score-circle">{int(match_score)}%</div>
                        <h3 style="color: {score_color};">{score_label}</h3>
                    </div>
                    
                    <div class="job-details">
                        <h2>{job_title}</h2>
                        <h3 style="color: #6B7280;">{company}</h3>
                        
                        <div style="margin: 15px 0;">
                            <p><strong>📍 Location:</strong> {location}</p>
                            <p><strong>💰 Salary:</strong> {salary}</p>
                            <p><strong>⏰ Type:</strong> {job_type}</p>
                        </div>
                        
                        {skills_html}
                        
                        <div style="margin: 20px 0;">
                            <a href="http://localhost:3000/job-seeker/dashboard" class="cta-button">
                                View Job Details
                            </a>
                        </div>
                    </div>
                    
                    <div style="background: #F3F4F6; padding: 20px; border-radius: 8px; margin: 20px 0;">
                        <h4>💡 Why This Job Matches You:</h4>
                        <ul>
                            <li>Your skills align with {len(required_skills)} required skills</li>
                            <li>Experience level matches your background</li>
                            <li>Location preferences are compatible</li>
                        </ul>
                    </div>
                    
                    <div style="text-align: center; margin: 30px 0;">
                        <a href="http://localhost:3000/job-seeker/dashboard" class="cta-button">
                            Go to Dashboard
                        </a>
                    </div>
                </div>
                
                <div class="footer">
                    <p>This email was sent by JobFinder AI's intelligent matching system.</p>
                    <p>To unsubscribe from job notifications, <a href="#">click here</a></p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html_content

class AIJobNotificationService:
    """
    Main service that coordinates AI job matching and email notifications
    """
    
    def __init__(self):
        self.job_matcher = AIJobMatcher()
        self.email_service = EmailNotificationService()
        logger.info("AI Job Notification Service initialized")
    
    async def process_new_job_posting(
        self, 
        job_posting: Dict, 
        job_seekers: List[Dict]
    ) -> Dict:
        """
        Process a new job posting and send notifications to matching job seekers
        """
        try:
            logger.info(f"Processing new job posting: {job_posting.get('title', 'Unknown')}")
            
            # Analyze job requirements using AI
            job_analysis = await self.job_matcher.analyze_job_requirements(job_posting)
            logger.info(f"Job analysis completed: {len(job_analysis.get('required_skills', []))} skills identified")
            
            # Find matching job seekers
            matches = []
            notifications_sent = 0
            
            for job_seeker in job_seekers:
                # Calculate match score
                match_score = await self.job_matcher.calculate_match_score(job_analysis, job_seeker)
                
                # Only notify if match score is above threshold
                if match_score >= 60:  # Configurable threshold
                    matches.append({
                        'job_seeker': job_seeker,
                        'match_score': match_score,
                        'job_analysis': job_analysis
                    })
            
            # Sort by match score (highest first)
            matches.sort(key=lambda x: x['match_score'], reverse=True)
            
            logger.info(f"Found {len(matches)} matching job seekers")
            
            # Send notifications to top matches
            for match in matches[:10]:  # Limit to top 10 matches
                job_seeker = match['job_seeker']
                match_score = match['match_score']
                
                # Send email notification
                email_sent = await self.email_service.send_job_notification(
                    job_seeker['email'],
                    f"{job_seeker.get('first_name', '')} {job_seeker.get('last_name', '')}".strip(),
                    job_posting,
                    match_score,
                    match['job_analysis']
                )
                
                if email_sent:
                    notifications_sent += 1
            
            return {
                'success': True,
                'job_posting_id': job_posting.get('id'),
                'job_title': job_posting.get('title'),
                'total_job_seekers': len(job_seekers),
                'matching_job_seekers': len(matches),
                'notifications_sent': notifications_sent,
                'top_match_score': matches[0]['match_score'] if matches else 0,
                'job_analysis': job_analysis
            }
            
        except Exception as e:
            logger.error(f"Error processing job posting: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    async def send_daily_job_digest(
        self, 
        job_seekers: List[Dict], 
        recent_jobs: List[Dict]
    ) -> Dict:
        """
        Send daily digest of new job opportunities to all premium job seekers
        """
        try:
            logger.info("Sending daily job digest to premium job seekers")
            
            notifications_sent = 0
            
            for job_seeker in job_seekers:
                # Find top 3 matching jobs for this job seeker
                job_matches = []
                
                for job in recent_jobs:
                    job_analysis = await self.job_matcher.analyze_job_requirements(job)
                    match_score = await self.job_matcher.calculate_match_score(job_analysis, job_seeker)
                    
                    if match_score >= 50:  # Lower threshold for digest
                        job_matches.append({
                            'job': job,
                            'match_score': match_score
                        })
                
                # Sort by match score and take top 3
                job_matches.sort(key=lambda x: x['match_score'], reverse=True)
                top_jobs = job_matches[:3]
                
                if top_jobs:
                    # Send digest email
                    email_sent = await self._send_daily_digest_email(
                        job_seeker,
                        top_jobs
                    )
                    
                    if email_sent:
                        notifications_sent += 1
            
            return {
                'success': True,
                'total_job_seekers': len(job_seekers),
                'notifications_sent': notifications_sent,
                'jobs_analyzed': len(recent_jobs)
            }
            
        except Exception as e:
            logger.error(f"Error sending daily digest: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    async def _send_daily_digest_email(self, job_seeker: Dict, top_jobs: List[Dict]) -> bool:
        """
        Send daily digest email with top job matches
        """
        try:
            subject = f"📧 Your Daily Job Digest - {len(top_jobs)} New Opportunities"
            
            # Generate digest email content
            email_content = self._generate_digest_email_content(job_seeker, top_jobs)
            
            # Send email
            return await self.email_service.send_job_notification(
                job_seeker['email'],
                f"{job_seeker.get('first_name', '')} {job_seeker.get('last_name', '')}".strip(),
                {'title': 'Daily Digest', 'company': 'JobFinder AI'},  # Placeholder
                0,  # No specific match score for digest
                {}
            )
            
        except Exception as e:
            logger.error(f"Error sending digest email: {e}")
            return False
    
    def _generate_digest_email_content(self, job_seeker: Dict, top_jobs: List[Dict]) -> str:
        """
        Generate daily digest email content
        """
        job_seeker_name = f"{job_seeker.get('first_name', '')} {job_seeker.get('last_name', '')}".strip()
        
        jobs_html = ""
        for i, job_match in enumerate(top_jobs, 1):
            job = job_match['job']
            match_score = job_match['match_score']
            
            score_color = "#10B981" if match_score >= 80 else "#F59E0B" if match_score >= 60 else "#EF4444"
            
            jobs_html += f"""
            <div style="background: white; padding: 20px; border-radius: 8px; margin: 15px 0; border-left: 4px solid {score_color};">
                <h3 style="margin: 0 0 10px 0;">{i}. {job.get('title', 'Position')}</h3>
                <p style="color: #6B7280; margin: 0 0 10px 0;">{job.get('company', 'Company')}</p>
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="color: #6B7280;">📍 {job.get('location', 'Location')}</span>
                    <span style="background: {score_color}; color: white; padding: 4px 8px; border-radius: 4px; font-size: 12px;">
                        {int(match_score)}% Match
                    </span>
                </div>
            </div>
            """
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Daily Job Digest</title>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #10B981 0%, #059669 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
                .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
                .cta-button {{ display: inline-block; background: #10B981; color: white; padding: 15px 30px; text-decoration: none; border-radius: 5px; font-weight: bold; margin: 20px 0; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>📧 Your Daily Job Digest</h1>
                    <p>Hi {job_seeker_name}, here are today's top job opportunities for you!</p>
                </div>
                
                <div class="content">
                    <h2>🎯 Top {len(top_jobs)} Job Matches</h2>
                    {jobs_html}
                    
                    <div style="text-align: center; margin: 30px 0;">
                        <a href="http://localhost:3000/job-seeker/dashboard" class="cta-button">
                            View All Jobs
                        </a>
                    </div>
                    
                    <div style="background: #F3F4F6; padding: 20px; border-radius: 8px; margin: 20px 0;">
                        <h4>💡 Pro Tip:</h4>
                        <p>Jobs with higher match scores are more likely to be a great fit for your skills and experience. Consider applying to positions with 80%+ match scores first!</p>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html_content

# Export the main service
ai_notification_service = AIJobNotificationService() 