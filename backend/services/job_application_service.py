from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from database.models import (
    JobApplication, SavedJob, JobPosting, CandidateVetting,
    SubscriptionTier, EmployerSubscription
)
from database.database import SessionLocal
from datetime import datetime
import json

class JobApplicationService:
    def __init__(self):
        pass
    
    def apply_for_job(self, application_data: Dict) -> Dict:
        """
        Apply for a job posting
        """
        db = SessionLocal()
        try:
            # Check if job posting exists and is active
            job_posting = db.query(JobPosting).filter(
                JobPosting.id == application_data["job_posting_id"],
                JobPosting.is_active == True,
                JobPosting.is_verified == True,
                JobPosting.is_filled == False
            ).first()
            
            if not job_posting:
                return {"success": False, "error": "Job posting not found or not available"}
            
            # Check if already applied
            existing_application = db.query(JobApplication).filter(
                JobApplication.job_posting_id == application_data["job_posting_id"],
                JobApplication.applicant_email == application_data["applicant_email"]
            ).first()
            
            if existing_application:
                return {"success": False, "error": "Already applied for this job"}
            
            # Create application
            application = JobApplication(
                job_posting_id=application_data["job_posting_id"],
                applicant_email=application_data["applicant_email"],
                applicant_name=application_data["applicant_name"],
                resume_url=application_data.get("resume_url"),
                cover_letter=application_data.get("cover_letter"),
                status="pending"
            )
            
            db.add(application)
            
            # Update job posting application count
            job_posting.applications_count += 1
            
            db.commit()
            
            return {
                "success": True,
                "message": "Application submitted successfully",
                "application_id": application.id
            }
            
        except Exception as e:
            db.rollback()
            return {"success": False, "error": str(e)}
        finally:
            db.close()
    
    def save_job(self, save_data: Dict) -> Dict:
        """
        Save a job for later viewing
        """
        db = SessionLocal()
        try:
            # Check if already saved
            existing_save = db.query(SavedJob).filter(
                SavedJob.job_posting_id == save_data["job_posting_id"],
                SavedJob.user_email == save_data["user_email"]
            ).first()
            
            if existing_save:
                return {"success": False, "error": "Job already saved"}
            
            # Create saved job
            saved_job = SavedJob(
                job_posting_id=save_data["job_posting_id"],
                user_email=save_data["user_email"],
                notes=save_data.get("notes")
            )
            
            db.add(saved_job)
            db.commit()
            
            return {
                "success": True,
                "message": "Job saved successfully",
                "saved_job_id": saved_job.id
            }
            
        except Exception as e:
            db.rollback()
            return {"success": False, "error": str(e)}
        finally:
            db.close()
    
    def get_saved_jobs(self, user_email: str) -> Dict:
        """
        Get all saved jobs for a user
        """
        db = SessionLocal()
        try:
            saved_jobs = db.query(SavedJob).filter(
                SavedJob.user_email == user_email
            ).all()
            
            return {
                "success": True,
                "saved_jobs": [
                    {
                        "id": sj.id,
                        "job_posting_id": sj.job_posting_id,
                        "saved_at": sj.saved_at,
                        "notes": sj.notes,
                        "job_posting": {
                            "id": sj.job_posting.id,
                            "title": sj.job_posting.title,
                            "company": sj.job_posting.employer.company_name,
                            "location": sj.job_posting.location,
                            "is_active": sj.job_posting.is_active
                        }
                    }
                    for sj in saved_jobs
                ]
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
        finally:
            db.close()
    
    def get_applications_for_job(self, job_posting_id: int, employer_id: int) -> Dict:
        """
        Get all applications for a specific job (employer only)
        """
        db = SessionLocal()
        try:
            # Verify employer owns this job
            job_posting = db.query(JobPosting).filter(
                JobPosting.id == job_posting_id,
                JobPosting.employer_id == employer_id
            ).first()
            
            if not job_posting:
                return {"success": False, "error": "Job posting not found or unauthorized"}
            
            applications = db.query(JobApplication).filter(
                JobApplication.job_posting_id == job_posting_id
            ).all()
            
            return {
                "success": True,
                "applications": [
                    {
                        "id": app.id,
                        "applicant_email": app.applicant_email,
                        "applicant_name": app.applicant_name,
                        "resume_url": app.resume_url,
                        "cover_letter": app.cover_letter,
                        "status": app.status,
                        "applied_at": app.applied_at,
                        "reviewed_at": app.reviewed_at,
                        "notes": app.notes
                    }
                    for app in applications
                ]
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
        finally:
            db.close()
    
    def update_application_status(self, application_id: int, employer_id: int, status: str, notes: str = None) -> Dict:
        """
        Update application status (employer only)
        """
        db = SessionLocal()
        try:
            # Get application and verify employer owns the job
            application = db.query(JobApplication).join(JobPosting).filter(
                JobApplication.id == application_id,
                JobPosting.employer_id == employer_id
            ).first()
            
            if not application:
                return {"success": False, "error": "Application not found or unauthorized"}
            
            # Update status
            application.status = status
            application.reviewed_at = datetime.utcnow()
            if notes:
                application.notes = notes
            
            db.commit()
            
            return {
                "success": True,
                "message": "Application status updated successfully",
                "application_id": application_id,
                "new_status": status
            }
            
        except Exception as e:
            db.rollback()
            return {"success": False, "error": str(e)}
        finally:
            db.close()
    
    def vet_candidate(self, application_id: int, employer_id: int) -> Dict:
        """
        AI-based candidate vetting (premium tier only)
        """
        db = SessionLocal()
        try:
            # Check if employer has premium subscription
            subscription = db.query(EmployerSubscription).join(SubscriptionTier).filter(
                EmployerSubscription.employer_id == employer_id,
                EmployerSubscription.is_active == True,
                SubscriptionTier.ai_candidate_vetting == True
            ).first()
            
            if not subscription:
                return {"success": False, "error": "AI candidate vetting requires premium subscription"}
            
            # Get application and verify employer owns the job
            application = db.query(JobApplication).join(JobPosting).filter(
                JobApplication.id == application_id,
                JobPosting.employer_id == employer_id
            ).first()
            
            if not application:
                return {"success": False, "error": "Application not found or unauthorized"}
            
            # Check if already vetted
            existing_vetting = db.query(CandidateVetting).filter(
                CandidateVetting.application_id == application_id
            ).first()
            
            if existing_vetting:
                return {"success": False, "error": "Candidate already vetted"}
            
            # Perform AI vetting (mock for now, can be enhanced with real AI)
            vetting_result = self._perform_ai_vetting(application)
            
            # Create vetting record
            vetting = CandidateVetting(
                application_id=application_id,
                vetting_score=vetting_result["score"],
                ai_analysis=vetting_result["analysis"],
                strengths=vetting_result["strengths"],
                weaknesses=vetting_result["weaknesses"],
                recommendations=vetting_result["recommendations"]
            )
            
            db.add(vetting)
            db.commit()
            
            return {
                "success": True,
                "message": "Candidate vetted successfully",
                "vetting_id": vetting.id,
                "vetting_score": vetting.vetting_score
            }
            
        except Exception as e:
            db.rollback()
            return {"success": False, "error": str(e)}
        finally:
            db.close()
    
    def _perform_ai_vetting(self, application: JobApplication) -> Dict:
        """
        Mock AI vetting - can be enhanced with real AI analysis
        """
        # This is a mock implementation
        # In production, this would use OpenAI or other AI services
        
        cover_letter = application.cover_letter or ""
        name = application.applicant_name or ""
        
        # Simple scoring based on content length and keywords
        score = 50  # Base score
        
        if len(cover_letter) > 200:
            score += 20
        if len(cover_letter) > 500:
            score += 10
        
        # Check for professional keywords
        professional_keywords = ["experience", "skills", "team", "leadership", "project", "results"]
        for keyword in professional_keywords:
            if keyword.lower() in cover_letter.lower():
                score += 5
        
        # Generate mock analysis
        if score >= 80:
            analysis = "Strong candidate with excellent qualifications"
            strengths = "Professional communication, relevant experience, clear career goals"
            weaknesses = "Could provide more specific examples"
            recommendations = "Strongly recommend for interview"
        elif score >= 60:
            analysis = "Good candidate with solid background"
            strengths = "Good communication skills, relevant background"
            weaknesses = "Cover letter could be more detailed"
            recommendations = "Recommend for interview"
        else:
            analysis = "Candidate needs improvement"
            strengths = "Shows interest in the position"
            weaknesses = "Cover letter too brief, lacks specific details"
            recommendations = "Consider requesting more information"
        
        return {
            "score": min(100, score),
            "analysis": analysis,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "recommendations": recommendations
        } 