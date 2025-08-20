import asyncio
from typing import Dict, Optional
from database.database import SessionLocal
from database.models import JobPosting, JobVerification, Employer
from services.job_validator import JobValidator
import json
from datetime import datetime

class JobVerificationService:
    def __init__(self):
        self.job_validator = JobValidator()
    
    async def verify_job_posting(self, job_posting_id: int) -> Dict:
        """
        Verify a job posting using AI validation
        """
        db = SessionLocal()
        try:
            # Get the job posting
            job_posting = db.query(JobPosting).filter(JobPosting.id == job_posting_id).first()
            if not job_posting:
                return {"success": False, "error": "Job posting not found"}
            
            # Use JobValidator to get validation result
            job_validator = JobValidator()
            
            # Create a mock URL for validation (since we don't have a real URL)
            mock_url = f"https://ghostproof-ai.com/jobs/{job_posting_id}"
            
            # Get validation result
            validation_result = await job_validator.validate_job(mock_url)
            
            # Extract verification score and determine status
            ghost_score = validation_result.get("ghost_score", 50)
            
            # Determine verification status based on score
            if ghost_score >= 70:
                verification_status = "verified"
                is_verified = True
            elif ghost_score >= 40:
                verification_status = "suspicious"
                is_verified = False
            else:
                verification_status = "rejected"
                is_verified = False
            
            # Create verification record
            verification = JobVerification(
                job_posting_id=job_posting_id,
                verification_score=ghost_score,
                verification_status=verification_status,
                ai_analysis=json.dumps(validation_result),
                red_flags=json.dumps(validation_result.get("red_flags", [])),
                legitimacy_indicators=json.dumps(validation_result.get("legitimacy_indicators", [])),
                recommendations=json.dumps(validation_result.get("recommendations", [])),
                verification_method="enhanced_text_analysis"
            )
            
            db.add(verification)
            db.commit()
            
            # Update job posting with verification results
            job_posting.is_verified = is_verified
            job_posting.verification_score = ghost_score
            job_posting.verification_details = json.dumps({
                "verification_date": verification.verification_date.isoformat() if verification.verification_date else None,
                "verification_status": verification_status,
                "ai_analysis": validation_result.get("deep_research_validation", {}),
                "fallback_analysis": self._perform_fallback_analysis(job_posting)
            })
            
            # If job is rejected, deactivate it
            if verification_status == "rejected":
                job_posting.is_active = False
            
            db.commit()
            
            return {
                "success": True,
                "verification_score": ghost_score,
                "verification_status": verification_status,
                "is_verified": is_verified,
                "job_active": job_posting.is_active,
                "details": validation_result.get("deep_research_validation", {}),
                "fallback_analysis": self._perform_fallback_analysis(job_posting)
            }
            
        except Exception as e:
            db.rollback()
            return {"success": False, "error": str(e)}
        finally:
            db.close()
    
    def _perform_fallback_analysis(self, job_posting) -> Dict:
        """
        Perform fallback analysis when AI services are not available
        """
        try:
            analysis = {
                "method": "fallback_text_analysis",
                "confidence_score": 0,
                "red_flags": [],
                "legitimacy_indicators": [],
                "recommendations": []
            }
            
            # Analyze job title
            title = job_posting.title.lower()
            description = job_posting.description.lower() if job_posting.description else ""
            
            # Check for suspicious patterns in title
            suspicious_title_patterns = [
                "urgent", "immediate", "quick", "fast", "easy", "no experience",
                "work from anywhere", "make money fast", "get rich quick"
            ]
            
            for pattern in suspicious_title_patterns:
                if pattern in title:
                    analysis["red_flags"].append(f"Suspicious title pattern: '{pattern}'")
                    analysis["confidence_score"] -= 15
            
            # Check for legitimate patterns in title
            legitimate_title_patterns = [
                "engineer", "developer", "manager", "analyst", "specialist",
                "lead", "senior", "junior", "associate", "director"
            ]
            
            for pattern in legitimate_title_patterns:
                if pattern in title:
                    analysis["legitimacy_indicators"].append(f"Professional title pattern: '{pattern}'")
                    analysis["confidence_score"] += 10
            
            # Analyze description length and content
            if job_posting.description:
                desc_length = len(job_posting.description)
                if desc_length < 100:
                    analysis["red_flags"].append("Very short job description")
                    analysis["confidence_score"] -= 20
                elif desc_length > 500:
                    analysis["legitimacy_indicators"].append("Detailed job description")
                    analysis["confidence_score"] += 15
                
                # Check for specific job requirements
                if any(word in description for word in ["experience", "skills", "qualifications", "requirements"]):
                    analysis["legitimacy_indicators"].append("Contains specific job requirements")
                    analysis["confidence_score"] += 10
                
                # Check for company information
                if any(word in description for word in ["company", "organization", "team", "department"]):
                    analysis["legitimacy_indicators"].append("Contains company context")
                    analysis["confidence_score"] += 5
            
            # Check for salary information
            if job_posting.salary_range:
                analysis["legitimacy_indicators"].append("Salary range provided")
                analysis["confidence_score"] += 10
            
            # Check for benefits information
            if job_posting.benefits:
                analysis["legitimacy_indicators"].append("Benefits information provided")
                analysis["confidence_score"] += 5
            
            # Check for location information
            if job_posting.location and job_posting.location != "Unknown Location":
                analysis["legitimacy_indicators"].append("Specific location provided")
                analysis["confidence_score"] += 5
            
            # Ensure confidence score is within bounds
            analysis["confidence_score"] = max(0, min(100, analysis["confidence_score"]))
            
            # Generate recommendations based on analysis
            if analysis["confidence_score"] < 50:
                analysis["recommendations"].extend([
                    "Review job description for completeness",
                    "Verify company information",
                    "Add specific job requirements",
                    "Include salary and benefits details"
                ])
            elif analysis["confidence_score"] < 70:
                analysis["recommendations"].extend([
                    "Consider adding more job details",
                    "Verify company legitimacy",
                    "Review job requirements clarity"
                ])
            else:
                analysis["recommendations"].append("Job posting appears legitimate")
            
            return analysis
            
        except Exception as e:
            return {
                "method": "fallback_analysis_error",
                "confidence_score": 50,
                "red_flags": ["Error in fallback analysis"],
                "legitimacy_indicators": [],
                "recommendations": ["Manual review recommended"],
                "error": str(e)
            }
    
    async def get_job_verification_history(self, job_posting_id: int) -> Dict:
        """
        Get verification history for a job posting
        """
        db = SessionLocal()
        try:
            verifications = db.query(JobVerification).filter(
                JobVerification.job_posting_id == job_posting_id
            ).order_by(JobVerification.verification_date.desc()).all()
            
            return {
                "success": True,
                "verifications": [
                    {
                        "id": v.id,
                        "verification_date": v.verification_date.isoformat(),
                        "verification_score": v.verification_score,
                        "verification_status": v.verification_status,
                        "ai_analysis": json.loads(v.ai_analysis) if v.ai_analysis else {},
                        "red_flags": json.loads(v.red_flags) if v.red_flags else [],
                        "legitimacy_indicators": json.loads(v.legitimacy_indicators) if v.legitimacy_indicators else [],
                        "recommendations": json.loads(v.recommendations) if v.recommendations else [],
                        "verification_method": v.verification_method
                    }
                    for v in verifications
                ]
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
        finally:
            db.close()
    
    async def mark_job_as_filled(self, job_posting_id: int, employer_id: int) -> Dict:
        """
        Mark a job as filled and remove it from active listings
        """
        db = SessionLocal()
        try:
            job_posting = db.query(JobPosting).filter(
                JobPosting.id == job_posting_id,
                JobPosting.employer_id == employer_id
            ).first()
            
            if not job_posting:
                return {"success": False, "error": "Job posting not found or unauthorized"}
            
            # Mark job as filled
            job_posting.is_filled = True
            job_posting.is_active = False
            job_posting.filled_date = datetime.utcnow()
            
            db.commit()
            
            return {
                "success": True,
                "message": "Job marked as filled and removed from active listings",
                "job_id": job_posting_id
            }
            
        except Exception as e:
            db.rollback()
            return {"success": False, "error": str(e)}
        finally:
            db.close()
    
    async def get_verification_stats(self, employer_id: int) -> Dict:
        """
        Get verification statistics for an employer
        """
        db = SessionLocal()
        try:
            job_postings = db.query(JobPosting).filter(JobPosting.employer_id == employer_id).all()
            
            total_jobs = len(job_postings)
            verified_jobs = len([j for j in job_postings if j.is_verified])
            suspicious_jobs = len([j for j in job_postings if j.verification_score < 70 and j.verification_score >= 60])
            rejected_jobs = len([j for j in job_postings if j.verification_score < 60])
            filled_jobs = len([j for j in job_postings if j.is_filled])
            active_jobs = len([j for j in job_postings if j.is_active])
            
            avg_verification_score = sum(j.verification_score for j in job_postings) / total_jobs if total_jobs > 0 else 0
            
            return {
                "success": True,
                "stats": {
                    "total_jobs": total_jobs,
                    "verified_jobs": verified_jobs,
                    "suspicious_jobs": suspicious_jobs,
                    "rejected_jobs": rejected_jobs,
                    "filled_jobs": filled_jobs,
                    "active_jobs": active_jobs,
                    "avg_verification_score": round(avg_verification_score, 2),
                    "verification_rate": round((verified_jobs / total_jobs * 100), 2) if total_jobs > 0 else 0
                }
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
        finally:
            db.close() 