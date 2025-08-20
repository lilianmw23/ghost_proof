from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from database.models import (
    JobPosting, JobRepostHistory, Employer
)
from database.database import SessionLocal
from datetime import datetime
import json

class JobRepostService:
    def __init__(self):
        pass
    
    def repost_job(self, repost_data: Dict, employer_id: int) -> Dict:
        """
        Repost a previously filled or closed job with required reason
        """
        db = SessionLocal()
        try:
            # Get the job posting and verify ownership
            job_posting = db.query(JobPosting).filter(
                JobPosting.id == repost_data["job_posting_id"],
                JobPosting.employer_id == employer_id
            ).first()
            
            if not job_posting:
                return {"success": False, "error": "Job posting not found or unauthorized"}
            
            # Get employer info
            employer = db.query(Employer).filter(Employer.id == employer_id).first()
            
            # Check if reason is provided
            if not repost_data.get("reason") or len(repost_data["reason"].strip()) < 10:
                return {"success": False, "error": "Reason for reposting is required and must be at least 10 characters"}
            
            # Record the repost history
            repost_history = JobRepostHistory(
                job_posting_id=job_posting.id,
                reason=repost_data["reason"],
                reposted_by=employer.email,
                previous_status="filled" if job_posting.is_filled else "inactive"
            )
            
            db.add(repost_history)
            
            # Reactivate the job
            job_posting.is_filled = False
            job_posting.is_active = True
            job_posting.filled_date = None
            job_posting.updated_at = datetime.utcnow()
            
            # Reset application count for new posting
            job_posting.applications_count = 0
            
            db.commit()
            
            return {
                "success": True,
                "message": "Job reposted successfully",
                "job_id": job_posting.id,
                "repost_history_id": repost_history.id
            }
            
        except Exception as e:
            db.rollback()
            return {"success": False, "error": str(e)}
        finally:
            db.close()
    
    def get_repost_history(self, job_posting_id: int, employer_id: int) -> Dict:
        """
        Get repost history for a specific job (employer only)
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
            
            # Get repost history
            repost_history = db.query(JobRepostHistory).filter(
                JobRepostHistory.job_posting_id == job_posting_id
            ).order_by(JobRepostHistory.reposted_at.desc()).all()
            
            return {
                "success": True,
                "repost_history": [
                    {
                        "id": rh.id,
                        "reposted_at": rh.reposted_at,
                        "reason": rh.reason,
                        "reposted_by": rh.reposted_by,
                        "previous_status": rh.previous_status
                    }
                    for rh in repost_history
                ]
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
        finally:
            db.close()
    
    def get_all_repost_history(self, employer_id: int) -> Dict:
        """
        Get repost history for all jobs of an employer
        """
        db = SessionLocal()
        try:
            # Get all jobs owned by employer
            job_ids = db.query(JobPosting.id).filter(
                JobPosting.employer_id == employer_id
            ).all()
            
            job_ids = [job[0] for job in job_ids]
            
            if not job_ids:
                return {"success": True, "repost_history": []}
            
            # Get repost history for all jobs
            repost_history = db.query(JobRepostHistory).filter(
                JobRepostHistory.job_posting_id.in_(job_ids)
            ).order_by(JobRepostHistory.reposted_at.desc()).all()
            
            return {
                "success": True,
                "repost_history": [
                    {
                        "id": rh.id,
                        "job_posting_id": rh.job_posting_id,
                        "job_title": rh.job_posting.title,
                        "reposted_at": rh.reposted_at,
                        "reason": rh.reason,
                        "reposted_by": rh.reposted_by,
                        "previous_status": rh.previous_status
                    }
                    for rh in repost_history
                ]
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
        finally:
            db.close() 