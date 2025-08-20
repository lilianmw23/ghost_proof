import hashlib
import jwt
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from database.database import SessionLocal
from database.models import Employer, JobPosting, JobApplication, PricingPlan, EmployerSubscription, SubscriptionTier

class EmployerService:
    def __init__(self):
        self.jwt_secret = os.getenv("JWT_SECRET", "your-secret-key")
    
    def _hash_password(self, password: str) -> str:
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def _verify_password(self, password: str, hashed: str) -> bool:
        """Verify password against hash"""
        return self._hash_password(password) == hashed
    
    def _create_jwt_token(self, employer_id: int, email: str, company_name: str) -> str:
        """Create JWT token for employer"""
        payload = {
            "employer_id": employer_id,
            "email": email,
            "company_name": company_name,
            "type": "employer",
            "exp": datetime.utcnow() + timedelta(days=30)
        }
        return jwt.encode(payload, self.jwt_secret, algorithm="HS256")
    
    def _check_subscription_status(self, employer_id: int) -> Dict:
        """Check if employer has an active subscription"""
        db = SessionLocal()
        try:
            # Check for active subscription in EmployerSubscription table
            active_subscription = db.query(EmployerSubscription).filter(
                EmployerSubscription.employer_id == employer_id,
                EmployerSubscription.is_active == True,
                EmployerSubscription.end_date > datetime.utcnow()
            ).first()
            
            if active_subscription:
                return {
                    "has_active_subscription": True,
                    "subscription_tier": active_subscription.tier.name if active_subscription.tier else "Unknown",
                    "expires_at": active_subscription.end_date.isoformat() if active_subscription.end_date else None,
                    "auto_renew": active_subscription.auto_renew
                }
            
            # Fallback: Check the legacy subscription fields in Employer table
            employer = db.query(Employer).filter(Employer.id == employer_id).first()
            if employer and employer.subscription_expires_at and employer.subscription_expires_at > datetime.utcnow():
                return {
                    "has_active_subscription": True,
                    "subscription_tier": employer.subscription_plan or "Unknown",
                    "expires_at": employer.subscription_expires_at.isoformat(),
                    "auto_renew": False  # Legacy subscriptions don't have auto-renew
                }
            
            return {
                "has_active_subscription": False,
                "subscription_tier": None,
                "expires_at": None,
                "auto_renew": False
            }
            
        except Exception as e:
            print(f"Error checking subscription status: {e}")
            return {
                "has_active_subscription": False,
                "subscription_tier": None,
                "expires_at": None,
                "auto_renew": False
            }
        finally:
            db.close()
    
    def register_employer(self, employer_data: Dict) -> Dict:
        """Register a new employer"""
        db = SessionLocal()
        try:
            # Check if email already exists
            existing_employer = db.query(Employer).filter(Employer.email == employer_data["email"]).first()
            if existing_employer:
                return {"success": False, "error": "Email already registered"}
            
            # Remove company name uniqueness check - allow multiple employers from same company
            # existing_company = db.query(Employer).filter(Employer.company_name == employer_data["company_name"]).first()
            # if existing_company:
            #     return {"success": False, "error": "Company name already registered"}
            
            # Create new employer
            new_employer = Employer(
                company_name=employer_data["company_name"],
                email=employer_data["email"],
                password_hash=self._hash_password(employer_data["password"]),
                company_description=employer_data.get("company_description"),
                industry=employer_data.get("industry"),
                company_size=employer_data.get("company_size"),
                website=employer_data.get("website"),
                location=employer_data.get("location")
            )
            
            db.add(new_employer)
            db.commit()
            db.refresh(new_employer)
            
            # Create JWT token
            token = self._create_jwt_token(new_employer.id, new_employer.email, new_employer.company_name)
            
            return {
                "success": True,
                "employer_id": new_employer.id,
                "company_name": new_employer.company_name,
                "email": new_employer.email,
                "token": token,
                "message": "Employer registered successfully"
            }
            
        except Exception as e:
            db.rollback()
            return {"success": False, "error": str(e)}
        finally:
            db.close()
    
    def login_employer(self, email: str, password: str) -> Dict:
        """Login employer - requires active subscription"""
        db = SessionLocal()
        try:
            employer = db.query(Employer).filter(Employer.email == email).first()
            if not employer:
                return {"success": False, "error": "Invalid credentials"}
            
            if not self._verify_password(password, employer.password_hash):
                return {"success": False, "error": "Invalid credentials"}
            
            # Check subscription status
            subscription_status = self._check_subscription_status(employer.id)
            
            if not subscription_status["has_active_subscription"]:
                return {
                    "success": False, 
                    "error": "Subscription required. Please purchase a subscription plan to access the employer portal.",
                    "subscription_required": True
                }
            
            # Create JWT token
            token = self._create_jwt_token(employer.id, employer.email, employer.company_name)
            
            return {
                "success": True,
                "employer_id": employer.id,
                "company_name": employer.company_name,
                "email": employer.email,
                "token": token,
                "subscription_plan": subscription_status["subscription_tier"],
                "subscription_expires_at": subscription_status["expires_at"],
                "message": "Login successful"
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
        finally:
            db.close()
    
    def create_job_posting(self, employer_id: int, job_data: Dict) -> Dict:
        """Create a new job posting"""
        db = SessionLocal()
        try:
            # Check if employer exists
            employer = db.query(Employer).filter(Employer.id == employer_id).first()
            if not employer:
                return {"success": False, "error": "Employer not found"}
            
            # Check active job limits based on subscription (basic implementation)
            # In production, you'd check actual subscription status
            active_jobs = db.query(JobPosting).filter(
                JobPosting.employer_id == employer_id,
                JobPosting.is_active == True
            ).count()
            
            # Basic plan allows 5 jobs, Professional 25, Enterprise unlimited
            if active_jobs >= 5:  # Basic limit
                return {"success": False, "error": "Job limit reached. Upgrade your plan to post more jobs."}
            
            # Create new job posting
            new_job = JobPosting(
                employer_id=employer_id,
                title=job_data.get("title"),
                description=job_data.get("description"),
                location=job_data.get("location"),
                job_type=job_data.get("job_type"),
                experience_level=job_data.get("experience_level"),
                salary_range=job_data.get("salary_range"),
                requirements=job_data.get("requirements"),
                benefits=job_data.get("benefits"),
                is_active=True,
                is_verified=False,  # Will be verified by AI
                verification_score=0.0,
                is_filled=False,
                applications_count=0,
                views_count=0
            )
            
            db.add(new_job)
            db.commit()
            db.refresh(new_job)
            
            return {
                "success": True,
                "message": "Job posting created successfully. It will be verified by AI before going live.",
                "job_id": new_job.id,
                "verification_required": True
            }
            
        except Exception as e:
            db.rollback()
            return {"success": False, "error": str(e)}
        finally:
            db.close()
    
    def get_employer_jobs(self, employer_id: int) -> Dict:
        """Get all job postings for an employer"""
        db = SessionLocal()
        try:
            jobs = db.query(JobPosting).filter(JobPosting.employer_id == employer_id).all()
            
            job_list = []
            for job in jobs:
                job_list.append({
                    "id": job.id,
                    "title": job.title,
                    "description": job.description[:200] + "..." if len(job.description) > 200 else job.description,
                    "location": job.location,
                    "job_type": job.job_type,
                    "experience_level": job.experience_level,
                    "salary_range": job.salary_range,
                    "requirements": job.requirements,
                    "benefits": job.benefits,
                    "is_active": job.is_active,
                    "is_verified": job.is_verified,
                    "verification_score": job.verification_score,
                    "is_filled": job.is_filled,
                    "filled_date": job.filled_date.isoformat() if job.filled_date else None,
                    "applications_count": job.applications_count,
                    "views_count": job.views_count,
                    "created_at": job.created_at.isoformat() if job.created_at else None,
                    "updated_at": job.updated_at.isoformat() if job.updated_at else None,
                    "status": self._get_job_status(job)
                })
            
            return {
                "success": True,
                "jobs": job_list,
                "total": len(job_list)
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
        finally:
            db.close()
    
    def _get_job_status(self, job: JobPosting) -> str:
        """Get human-readable job status"""
        if job.is_filled:
            return "Filled"
        elif not job.is_active:
            return "Inactive"
        elif not job.is_verified:
            return "Pending Verification"
        elif job.verification_score >= 80:
            return "Verified"
        elif job.verification_score >= 60:
            return "Suspicious"
        else:
            return "Rejected"
    
    def get_job_applications(self, job_id: int, employer_id: int) -> Dict:
        """Get applications for a specific job"""
        db = SessionLocal()
        try:
            # Verify job belongs to employer
            job = db.query(JobPosting).filter(
                JobPosting.id == job_id,
                JobPosting.employer_id == employer_id
            ).first()
            
            if not job:
                return {"success": False, "error": "Job not found or access denied"}
            
            applications = db.query(JobApplication).filter(JobApplication.job_posting_id == job_id).order_by(JobApplication.applied_at.desc()).all()
            
            app_list = []
            for app in applications:
                app_list.append({
                    "id": app.id,
                    "applicant_name": app.applicant_name,
                    "applicant_email": app.applicant_email,
                    "status": app.status,
                    "applied_at": app.applied_at.isoformat() if app.applied_at else None,
                    "resume_url": app.resume_url,
                    "cover_letter": app.cover_letter
                })
            
            return {
                "success": True,
                "applications": app_list,
                "total": len(app_list)
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
        finally:
            db.close()
    
    def update_application_status(self, application_id: int, employer_id: int, status: str, notes: Optional[str] = None) -> Dict:
        """Update application status"""
        db = SessionLocal()
        try:
            # Get application and verify job belongs to employer
            application = db.query(JobApplication).join(JobPosting).filter(
                JobApplication.id == application_id,
                JobPosting.employer_id == employer_id
            ).first()
            
            if not application:
                return {"success": False, "error": "Application not found or access denied"}
            
            application.status = status
            application.notes = notes
            application.reviewed_at = datetime.utcnow()
            
            db.commit()
            
            return {
                "success": True,
                "message": f"Application status updated to {status}"
            }
            
        except Exception as e:
            db.rollback()
            return {"success": False, "error": str(e)}
        finally:
            db.close()
    
    def get_pricing_plans(self) -> Dict:
        """Get available pricing plans"""
        db = SessionLocal()
        try:
            plans = db.query(PricingPlan).filter(PricingPlan.is_active == True).all()
            
            plan_list = []
            for plan in plans:
                plan_list.append({
                    "id": plan.id,
                    "name": plan.name,
                    "price": plan.price / 100,  # Convert cents to dollars
                    "currency": plan.currency,
                    "job_posts_limit": plan.job_posts_limit,
                    "featured_jobs_limit": plan.featured_jobs_limit,
                    "duration_days": plan.duration_days,
                    "features": plan.features
                })
            
            return {
                "success": True,
                "plans": plan_list
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
        finally:
            db.close()
    
    def verify_employer_token(self, token: str) -> Optional[Dict]:
        """Verify employer JWT token"""
        try:
            payload = jwt.decode(token, self.jwt_secret, algorithms=["HS256"])
            if payload.get("type") != "employer":
                return None
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
    
    def create_subscription(self, employer_id: int, tier_name: str, duration_months: int = 1) -> Dict:
        """Create a new subscription for an employer"""
        db = SessionLocal()
        try:
            # Get the subscription tier
            tier = db.query(SubscriptionTier).filter(SubscriptionTier.name == tier_name).first()
            if not tier:
                return {"success": False, "error": f"Subscription tier '{tier_name}' not found"}
            
            # Calculate end date
            end_date = datetime.utcnow() + timedelta(days=30 * duration_months)
            
            # Create new subscription
            new_subscription = EmployerSubscription(
                employer_id=employer_id,
                tier_id=tier.id,
                start_date=datetime.utcnow(),
                end_date=end_date,
                is_active=True,
                auto_renew=True
            )
            
            db.add(new_subscription)
            db.commit()
            db.refresh(new_subscription)
            
            return {
                "success": True,
                "subscription_id": new_subscription.id,
                "tier_name": tier.name,
                "start_date": new_subscription.start_date.isoformat(),
                "end_date": new_subscription.end_date.isoformat(),
                "message": f"Subscription to {tier.name} plan created successfully"
            }
            
        except Exception as e:
            db.rollback()
            return {"success": False, "error": str(e)}
        finally:
            db.close()
    
    def get_subscription_info(self, employer_id: int) -> Dict:
        """Get detailed subscription information for an employer"""
        subscription_status = self._check_subscription_status(employer_id)
        
        if not subscription_status["has_active_subscription"]:
            return {
                "has_subscription": False,
                "message": "No active subscription found. Please purchase a plan to access the employer portal."
            }
        
        return {
            "has_subscription": True,
            "tier": subscription_status["subscription_tier"],
            "expires_at": subscription_status["expires_at"],
            "auto_renew": subscription_status["auto_renew"],
            "status": "active"
        } 