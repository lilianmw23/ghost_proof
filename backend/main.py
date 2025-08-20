import os
import sys
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Depends, Request, Header, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import requests
import hashlib
import time
from datetime import datetime, timedelta
import jwt
from collections import defaultdict
import json
from dotenv import load_dotenv
from sqlalchemy.orm import Session
import stripe
from passlib.context import CryptContext
import logging

# Load environment variables from .env file
load_dotenv(".env")

# Initialize password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# IMPORTANT: Employers must have an active subscription to login and access the system
# The subscription check is implemented in the employer login endpoint
# Subscriptions are automatically created when Stripe payments are completed via webhook

# Add the current directory to the path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import services
from services.job_validator import JobValidator
from services.cover_letter_generator import CoverLetterGenerator
from services.auth_service import AuthService
from services.payment_service import PaymentService
from services.crew_service import CrewService
from services.employer_service import EmployerService
from services.job_verification_service import JobVerificationService
from services.job_search_service import JobSearchService
from services.job_application_service import JobApplicationService
from services.job_repost_service import JobRepostService
from services.ai_notification_service import ai_notification_service

# Import database components
try:
    from database.database import get_db, create_tables, SessionLocal
    from database.models import (
        User, JobValidation, Application, Payment, Employer, 
        JobPosting, JobApplication, PricingPlan, EmployerSubscription, 
        JobVerification, SavedJob, JobRepostHistory, SubscriptionTier, 
        CandidateVetting, JobApplicationCreate, SavedJobCreate, JobRepostCreate,
        JobSeeker, JobSearch
    )
    DATABASE_AVAILABLE = True
except ImportError:
    # Mock classes if database is not available
    class User: pass
    class JobValidation: pass
    class Application: pass
    class Payment: pass
    def get_db(): pass
    def create_tables(): pass
    DATABASE_AVAILABLE = False

# Database session context manager
def get_db_session():
    """Get a database session with proper context management"""
    if not DATABASE_AVAILABLE:
        print("Database not available")
        return None
    
    try:
        print("Creating database session...")
        db = SessionLocal()
        print("Database session created successfully")
        return db
    except Exception as e:
        print(f"Database session error: {e}")
        print(f"Error type: {type(e).__name__}")
        import traceback
        traceback.print_exc()
        return None

def close_db_session(db: Session):
    """Close database session safely"""
    if db:
        try:
            db.close()
        except Exception as e:
            print(f"Error closing database session: {e}")

# Initialize FastAPI app
app = FastAPI(
    title="GhostProof AI",
    description="API for detecting fake job postings and automating applications",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
job_validator = JobValidator()
cover_letter_generator = CoverLetterGenerator()
auth_service = AuthService()
# payment_service = PaymentService()  # Remove direct instantiation
crew_service = CrewService()
employer_service = EmployerService()
job_verification_service = JobVerificationService()
job_application_service = JobApplicationService()
job_repost_service = JobRepostService()

# Lazy-loaded PaymentService to ensure environment variables are loaded first
def get_payment_service():
    """Get PaymentService instance with proper environment variable loading"""
    if not hasattr(get_payment_service, '_instance'):
        get_payment_service._instance = PaymentService()
    return get_payment_service._instance

# Initialize job search service
try:
    from services.job_search_service import JobSearchService
    job_search_service = JobSearchService()
    print("Job search service initialized successfully")
except ImportError as e:
    print(f"Could not import job search service: {e}")
    job_search_service = None

# Create database tables on startup
@app.on_event("startup")
async def startup_event():
    try:
        create_tables()
        print("Database tables created successfully")
    except Exception as e:
        print(f"Database initialization error: {e}")

# Pydantic models for authentication
class TrialSignupRequest(BaseModel):
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

class AuthResponse(BaseModel):
    success: bool
    token: Optional[str] = None
    error: Optional[str] = None

class ForgotPasswordRequest(BaseModel):
    email: str

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str

# New models for job search functionality
class JobSearchRequest(BaseModel):
    job_title: str
    location: Optional[str] = None
    skills: Optional[List[str]] = None
    company: Optional[str] = None
    remote_only: Optional[bool] = False
    experience_level: Optional[str] = None  # entry, mid, senior, executive

class JobSearchResult(BaseModel):
    job_id: str
    title: str
    company: str
    location: str
    date_posted: Optional[str] = None
    job_url: str
    company_website: Optional[str] = None
    verification_status: str  # verified, pending, unverified
    confidence_score: int  # 0-100
    source: str  # linkedin, indeed, company_career, etc.
    description_preview: Optional[str] = None
    salary_range: Optional[str] = None
    job_type: Optional[str] = None  # full-time, part-time, contract, etc.

# In-memory storage for abuse prevention (in production, use Redis or database)
trial_signups = {}  # email -> timestamp
ip_attempts = defaultdict(lambda: {"count": 0, "first_attempt": 0})  # ip -> {count, first_attempt}

def get_client_ip(request: Request) -> str:
    """Get client IP address"""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0]
    return request.client.host

def check_abuse_prevention(email: str, ip: str) -> tuple[bool, str]:
    """Check for signup abuse"""
    current_time = time.time()
    
    # Check email reuse
    if email in trial_signups:
        last_signup = trial_signups[email]
        if current_time - last_signup < 86400:  # 24 hours
            return False, "This email already has an active trial"
    
    # Check IP rate limiting
    ip_data = ip_attempts[ip]
    if ip_data["count"] >= 3:  # Max 3 attempts per 24 hours
        if current_time - ip_data["first_attempt"] < 86400:  # 24 hours
            return False, "Too many signup attempts from this IP"
        else:
            # Reset if 24 hours passed
            ip_data["count"] = 0
            ip_data["first_attempt"] = current_time
    
    if ip_data["count"] == 0:
        ip_data["first_attempt"] = current_time
    ip_data["count"] += 1
    
    return True, ""

def create_trial_token(email: str, validations_remaining: int = 5) -> str:
    """Create a trial token for a user"""
    return jwt.encode(
        {
            "email": email,
            "exp": int(time.time()) + 86400 * 7,  # 7 days
            "trial": True,
            "validations_remaining": validations_remaining
        },
        JWT_SECRET,  # In production, use a proper secret key
        algorithm="HS256"
    )

def hash_password(password: str) -> str:
    """Hash password for storage"""
    import hashlib
    return hashlib.sha256(password.encode()).hexdigest()

# JWT Configuration
JWT_SECRET = os.getenv("JWT_SECRET", "your-secret-key-ghost-proof-ai-2024")  # In production, use a proper secret key

@app.post("/auth/trial-signup")
async def trial_signup(signup_request: TrialSignupRequest):
    """Handle trial signup with database storage"""
    email = signup_request.email.lower()
    
    # For now, use a default IP since we can't access the request object easily
    # In production, you'd want to properly extract the IP
    ip = "127.0.0.1"
    
    # Check for abuse
    allowed, error = check_abuse_prevention(email, ip)
    if not allowed:
        raise HTTPException(status_code=400, detail=error)
    
    # Store in database if available
    if DATABASE_AVAILABLE:
        try:
            db = get_db_session()
            if not db:
                raise HTTPException(status_code=503, detail="Database not available")
            
            # Check if user already exists
            existing_user = db.query(User).filter(User.email == email).first()
            if existing_user:
                # If it's a trial user, update password and refresh/extend trial window only if expired
                if existing_user.is_trial:
                    existing_user.password_hash = hash_password(signup_request.password)
                    if not existing_user.trial_expires_at or existing_user.trial_expires_at <= datetime.utcnow():
                        existing_user.trial_expires_at = datetime.utcnow() + timedelta(days=1)
                        existing_user.validations_remaining = 1
                    db.commit()
                else:
                    close_db_session(db)
                    raise HTTPException(status_code=400, detail="This email is already registered")
            else:
                # Create new trial user
                new_user = User(
                    email=email,
                    password_hash=hash_password(signup_request.password),
                    is_trial=True,
                    trial_expires_at=datetime.utcnow() + timedelta(days=1),
                    validations_remaining=1
                )
                db.add(new_user)
                db.commit()
            
            close_db_session(db)
            
            # Record signup in memory for abuse prevention
            trial_signups[email] = time.time()
            
            # Create trial token
            token = create_trial_token(email, 1)
            
            return {"success": True, "token": token, "validations_remaining": 1}
            
        except Exception as e:
            print(f"Database error during trial signup: {e}")
            # Fall back to memory-only storage
            pass
    
    # Fallback: memory-only storage
    trial_signups[email] = time.time()
    token = create_trial_token(email)
    
    return {"success": True, "token": token, "validations_remaining": 1}

@app.post("/auth/login")
async def login(request: LoginRequest):
    """Handle login with database verification"""
    email = request.email.lower()
    print(f"Login attempt for email: {email}")
    
    if DATABASE_AVAILABLE:
        print("Database is available, attempting login...")
        try:
            print("Getting database session...")
            db = get_db_session()
            if not db:
                print("Failed to get database session")
                raise HTTPException(status_code=503, detail="Database not available")

            print("Querying user from database...")
            user = db.query(User).filter(User.email == email).first()
            print(f"User found: {user is not None}")
            
            if user:
                print(f"User details - is_trial: {user.is_trial}, trial_expires_at: {user.trial_expires_at}")
                print(f"Password hash comparison: {user.password_hash == hash_password(request.password)}")
            
            if user and user.password_hash == hash_password(request.password):
                print("Password verified successfully")
                # Check if trial is still valid
                if user.is_trial and user.trial_expires_at and user.trial_expires_at > datetime.utcnow():
                    print("Creating trial token...")
                    token = jwt.encode(
                        {
                            "email": email,
                            "exp": int(time.time()) + 86400 * 30,  # 30 days
                            "trial": True,
                            "validations_remaining": user.validations_remaining
                        },
                        JWT_SECRET,
                        algorithm="HS256"
                    )
                    close_db_session(db)
                    print("Login successful for trial user")
                    return {"success": True, "token": token, "validations_remaining": user.validations_remaining}
                elif not user.is_trial:
                    print("Creating full user token...")
                    # Full user
                    token = jwt.encode(
                        {
                            "email": email,
                            "exp": int(time.time()) + 86400 * 30,  # 30 days
                            "trial": False
                        },
                        JWT_SECRET,
                        algorithm="HS256"
                    )
                    close_db_session(db)
                    print("Login successful for full user")
                    return {"success": True, "token": token}
                else:
                    close_db_session(db)
                    print("Trial expired")
                    raise HTTPException(status_code=400, detail="Trial has expired")
            else:
                close_db_session(db)
                print("Invalid credentials")
                raise HTTPException(status_code=401, detail="Invalid email or password")
                
        except Exception as e:
            error_msg = f"Database error during login: {str(e)}"
            print(f"EXCEPTION CAUGHT: {error_msg}")
            print(f"Error type: {type(e).__name__}")
            import traceback
            traceback.print_exc()
            close_db_session(db)
            raise HTTPException(status_code=500, detail=error_msg)
    
    print("Database not available")
    # If database is not available, raise error instead of falling back
    raise HTTPException(status_code=503, detail="Database not available")

@app.post("/auth/request-password-reset")
async def request_password_reset(req: ForgotPasswordRequest):
    if not DATABASE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Database not available")
    try:
        db = get_db_session()
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        user = db.query(User).filter(User.email == req.email.lower()).first()
        if not user:
            # Do not reveal existence
            close_db_session(db)
            return {"success": True}
        import secrets
        token = secrets.token_urlsafe(32)
        user.password_reset_token = token
        user.password_reset_expires_at = datetime.utcnow() + timedelta(hours=1)
        db.commit()
        close_db_session(db)
        # In production, email the token; for now return it for testing
        return {"success": True, "reset_token": token}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create reset token: {e}")

@app.post("/auth/reset-password")
async def reset_password(req: ResetPasswordRequest):
    if not DATABASE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Database not available")
    try:
        db = get_db_session()
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        user = db.query(User).filter(User.password_reset_token == req.token).first()
        if not user or not user.password_reset_expires_at or user.password_reset_expires_at < datetime.utcnow():
            close_db_session(db)
            raise HTTPException(status_code=400, detail="Invalid or expired token")
        user.password_hash = hash_password(req.new_password)
        user.password_reset_token = None
        user.password_reset_expires_at = None
        db.commit()
        close_db_session(db)
        return {"success": True}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to reset password: {e}")

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

# Job validation endpoint
@app.post("/validate-job")
async def validate_job(request: dict, client_request: Request):
    """Validate a job posting URL with trial tracking"""
    if not job_validator:
        raise HTTPException(status_code=503, detail="Job validation service not available")
    
    try:
        # Accept both job_url and jobUrl for compatibility, plus optional pasted description
        job_url = request.get("job_url") or request.get("jobUrl")
        job_description = request.get("jobDescription") or request.get("job_description")
        provided_title = request.get("jobTitle") or request.get("job_title")
        provided_company = request.get("company") or request.get("companyName")
        provided_location = request.get("location")
        
        if not job_url and not job_description:
            raise HTTPException(status_code=400, detail="Job URL or job description is required")
        
        # Check for authentication token
        auth_header = client_request.headers.get("Authorization")
        user_email = None
        is_trial = False
        validations_remaining = None
        
        if auth_header and auth_header.startswith("Bearer "):
            try:
                token = auth_header.split(" ")[1]
                payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
                user_email = payload.get("email")
                is_trial = payload.get("trial", False)
            except jwt.ExpiredSignatureError:
                raise HTTPException(status_code=401, detail="Token expired")
            except jwt.InvalidTokenError:
                raise HTTPException(status_code=401, detail="Invalid token")
        
        # Check trial limits from database
        if DATABASE_AVAILABLE and user_email and is_trial:
            try:
                db = get_db_session()
                if not db:
                    raise HTTPException(status_code=503, detail="Database not available")
                user = db.query(User).filter(User.email == user_email).first()
                if user and user.is_trial:
                    validations_remaining = user.validations_remaining
                    if validations_remaining <= 0:
                        close_db_session(db)
                        raise HTTPException(status_code=403, detail="Trial validations exhausted. Please upgrade to continue.")
                close_db_session(db)
            except HTTPException:
                raise
            except Exception as e:
                print(f"Error checking trial limits: {e}")
                if 'db' in locals():
                    close_db_session(db)
        
        # Choose validation strategy
        result = None
        if job_description:
            # Text-only validation path
            title = provided_title
            if not title:
                # Heuristic: first non-empty line as title
                first_line = (job_description or "").splitlines()[0:1]
                title = (first_line[0].strip() if first_line else "Unknown Title") or "Unknown Title"
            
            # Extract company from description
            extracted_company = None
            try:
                if getattr(job_validator, "custom_ai_model", None):
                    extracted_company = job_validator.custom_ai_model.extract_company_from_description(job_description, title)
                else:
                    # Fallback to internal extractor
                    extracted_company = job_validator._extract_company_from_description(job_description, title)  # type: ignore
            except Exception as e:
                print(f"Company extraction from text failed: {e}")
            
            company_val = provided_company or extracted_company or "Unknown Company"
            location_val = provided_location or "Unknown Location"
            job_info = {
                "title": title,
                "company": company_val,
                "location": location_val,
                "description": job_description,
            }
            
            # Company career page check if we have a company
            company_match = {"found": False, "reason": "Unable to verify"}
            if company_val and company_val != "Unknown Company":
                try:
                    company_match = await job_validator._check_company_careers(job_info)  # type: ignore
                except Exception as e:
                    print(f"Error checking company careers (text path): {e}")
            
            linkedin_analysis = {}
            
            # Enhanced validation for text-only path
            logo_validation = {"logo_extracted": False, "company_verified": False, "position_verified": False, "overall_confidence": 0.0}
            
            # Deep research validation using ChatGPT
            deep_research = await job_validator._perform_deep_research_validation(
                job_info, 
                company_val, 
                title
            )
            
            # Company career page research
            career_research = await job_validator._research_company_career_page(
                company_val,
                title
            )
            
            # Enhanced ghost score calculation
            ghost_score = job_validator._calculate_enhanced_ghost_score(
                job_info, company_match, linkedin_analysis, logo_validation, deep_research, career_research
            )
            
            # Run custom AI model if available
            custom_ai_prediction = None
            if getattr(job_validator, "custom_ai_model", None):
                try:
                    custom_ai_prediction = job_validator.custom_ai_model.predict(job_info)
                    if custom_ai_prediction.get("extracted_company"):
                        job_info["company"] = custom_ai_prediction["extracted_company"]
                    if custom_ai_prediction.get("is_ghost"):
                        ghost_score = min(100, ghost_score + 20)
                    else:
                        ghost_score = max(0, ghost_score - 10)
                except Exception as e:
                    print(f"Custom AI prediction (text path) failed: {e}")
            
            result = {
                "isValid": ghost_score < 70,
                "ghostScore": ghost_score,
                "companyMatch": company_match.get("found", False),
                "careerPageUrl": company_match.get("career_url"),
                "careerPageDetails": company_match.get("job_details"),
                "applicantCount": None,
                "hasHiredIndicator": None,
                "isExpired": False,
                "jobTitle": job_info.get("title", "Unknown"),
                "company": job_info.get("company", "Unknown"),
                "location": job_info.get("location", "Unknown"),
                "description": job_info.get("description", ""),
                "customAIPrediction": custom_ai_prediction,
                "logoValidation": logo_validation,
                "deepResearchValidation": deep_research,
                "careerPageResearch": career_research,
                "validationMethod": "enhanced_deep_research_text"
            }
        else:
            # URL-based validation path
            if not job_url:
                raise HTTPException(status_code=400, detail="Job URL is required when no description is provided")
            
            # Get enhanced validation result
            enhanced_result = await job_validator.validate_job(job_url)
            
            # Convert to legacy format for compatibility
            if enhanced_result.get("success"):
                # Prioritize logo validation career page URL if available
                logo_career_url = None
                if enhanced_result.get("logo_validation", {}).get("logo_info", {}).get("career_page_url"):
                    logo_career_url = enhanced_result.get("logo_validation", {}).get("logo_info", {}).get("career_page_url")
                
                result = {
                    "isValid": enhanced_result.get("is_valid", False),
                    "ghostScore": enhanced_result.get("ghost_score", 0),
                    "companyMatch": enhanced_result.get("company_match", {}).get("found", False),
                    "careerPageUrl": logo_career_url or enhanced_result.get("company_match", {}).get("career_url"),
                    "careerPageDetails": enhanced_result.get("company_match", {}).get("job_details"),
                    "applicantCount": enhanced_result.get("linkedin_analysis", {}).get("applicant_count"),
                    "hasHiredIndicator": enhanced_result.get("linkedin_analysis", {}).get("has_hired_indicator"),
                    "isExpired": enhanced_result.get("linkedin_analysis", {}).get("is_expired", False),
                    "jobTitle": enhanced_result.get("job_info", {}).get("title", "Unknown"),
                    "company": enhanced_result.get("job_info", {}).get("company", "Unknown"),
                    "location": enhanced_result.get("job_info", {}).get("location", "Unknown"),
                    "description": enhanced_result.get("job_info", {}).get("description", ""),
                    "customAIPrediction": enhanced_result.get("custom_ai_prediction"),
                    "logoValidation": enhanced_result.get("logo_validation", {}),
                    "deepResearchValidation": enhanced_result.get("deep_research_validation", {}),
                    "careerPageResearch": enhanced_result.get("career_page_research", {}),
                    "validationMethod": enhanced_result.get("validation_method", "enhanced_deep_research")
                }
            else:
                result = {
                    "isValid": False,
                    "ghostScore": 0,
                    "companyMatch": False,
                    "careerPageUrl": None,
                    "careerPageDetails": None,
                    "applicantCount": None,
                    "hasHiredIndicator": None,
                    "isExpired": False,
                    "jobTitle": "Unknown",
                    "company": "Unknown",
                    "location": "Unknown",
                    "description": "",
                    "customAIPrediction": None,
                    "logoValidation": {},
                    "validationMethod": "failed"
                }
        
        # Store validation in database if available
        if DATABASE_AVAILABLE and user_email:
            try:
                print(f"Attempting to store validation for user: {user_email}")
                db = get_db_session()
                if not db:
                    raise HTTPException(status_code=503, detail="Database not available")
                user = db.query(User).filter(User.email == user_email).first()
                
                if user:
                    print(f"Found user: {user.email}, ID: {user.id}")
                    # Create validation record
                    validation = JobValidation(
                        user_id=user.id,
                        job_url=job_url or "text-only",
                        job_title=result.get("jobTitle", ""),
                        company=result.get("company", ""),
                        location=result.get("location", ""),
                        description=result.get("description", ""),
                        ghost_score=result.get("ghostScore", 0),
                        is_valid=result.get("isValid", False),
                        company_match=result.get("companyMatch", False),
                        career_page_url=result.get("careerPageUrl"),
                        applicant_count=result.get("applicantCount"),
                        has_hired_indicator=result.get("hasHiredIndicator"),
                        is_expired=result.get("isExpired", False),
                        validation_data=json.dumps(result),
                        custom_ai_prediction=json.dumps(result.get("customAIPrediction")) if result.get("customAIPrediction") else None
                    )
                    db.add(validation)
                    
                    # Update trial usage
                    if user.is_trial and user.validations_remaining > 0:
                        user.validations_remaining -= 1
                        print(f"Updated validations remaining: {user.validations_remaining}")
                    
                    db.commit()
                    print(f"Successfully stored validation with ID: {validation.id}")
                    
                    # Update result with remaining validations
                    if user.is_trial:
                        result["validations_remaining"] = user.validations_remaining
                else:
                    print(f"User not found for email: {user_email}")
                
                close_db_session(db)
                        
            except Exception as e:
                print(f"Failed to store validation: {e}")
                import traceback
                traceback.print_exc()
                if 'db' in locals():
                    close_db_session(db)
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Job validation failed: {str(e)}")

# Cover letter generation endpoint
@app.post("/generate-cover-letter")
async def generate_cover_letter(request: dict):
    """
    Generate a cover letter using GPT-4
    """
    if not cover_letter_generator:
        raise HTTPException(status_code=503, detail="Cover letter generation service not available")
    
    try:
        job_description = request.get("jobDescription", "")
        resume_text = request.get("resumeText", "")
        
        if not job_description or not resume_text:
            raise HTTPException(status_code=400, detail="Job description and resume text are required")
        
        cover_letter = await cover_letter_generator.generate_cover_letter(job_description, resume_text)
        
        return {"cover_letter": cover_letter}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Cover letter generation failed: {str(e)}")

# Auto-application endpoint
@app.post("/auto-apply")
async def auto_apply(request: dict):
    """
    Automatically apply to a job with AI-generated cover letter
    """
    return {"success": True, "message": "Application submitted"}  # Mock response

# Payment endpoints
@app.post("/create-payment-intent")
async def create_payment_intent(request: dict):
    """
    Create a Stripe payment intent
    """
    try:
        amount = request.get("amount")
        currency = request.get("currency", "usd")
        
        if not amount:
            raise HTTPException(status_code=400, detail="Amount is required")
        
        payment_intent = await get_payment_service().create_payment_intent(amount, currency)
        
        return {"success": True, "clientSecret": payment_intent}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Payment intent creation failed: {str(e)}")

@app.post("/create-checkout-session")
async def create_checkout_session(request: dict):
    """
    Create a Stripe checkout session
    """
    try:
        price_id = request.get("price_id")
        success_url = request.get("success_url")
        cancel_url = request.get("cancel_url")
        customer_email = request.get("customer_email")
        metadata = request.get("metadata", {})
        
        if not price_id or not success_url or not cancel_url:
            raise HTTPException(status_code=400, detail="Price ID, success URL, and cancel URL are required")
        
        # Validate metadata for subscription creation
        if not metadata.get("user_id") or not metadata.get("plan_type"):
            raise HTTPException(status_code=400, detail="Metadata must include user_id and plan_type")
        
        # Create checkout session with enhanced options
        session_data = {
            "price_id": price_id,
            "success_url": success_url,
            "cancel_url": cancel_url,
            "customer_email": customer_email,
            "metadata": {
                **metadata,
                "employer_id": metadata["user_id"],  # Ensure employer_id is set
                "subscription_plan": metadata["plan_type"]  # Ensure subscription_plan is set
            }
        }
        
        print(f"Creating checkout session with data: {session_data}")
        session_result = await get_payment_service().create_checkout_session_enhanced(session_data)
        print(f"Checkout session result: {session_result}")
        
        if "error" in session_result:
            print(f"Payment service error: {session_result['error']}")
            raise HTTPException(status_code=500, detail=f"Payment service error: {session_result['error']}")
        
        if not session_result.get("url"):
            print(f"No URL in session result: {session_result}")
            raise HTTPException(status_code=500, detail="No checkout URL received from payment service")
        
        return {"success": True, "url": session_result.get("url")}
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        print(f"Unexpected error in checkout session creation: {str(e)}")
        print(f"Error type: {type(e).__name__}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Checkout session creation failed: {str(e)}")

# Dashboard endpoints
@app.get("/applications")
async def get_applications(request: Request):
    """
    Get user's applications
    """
    try:
        # Get auth token
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Authentication required")
        
        token = auth_header.split(" ")[1]
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        user_email = payload.get("email")
        
        if DATABASE_AVAILABLE:
            try:
                db = get_db_session()
                if not db:
                    raise HTTPException(status_code=503, detail="Database not available")
                user = db.query(User).filter(User.email == user_email).first()
                
                if user:
                    applications = db.query(Application).filter(Application.user_id == user.id).all()
                    close_db_session(db)
                    return {
                        "applications": [
                            {
                                "id": app.id,
                                "job_title": app.job_title,
                                "company": app.company,
                                "status": app.status,
                                "created_at": app.created_at.isoformat() if app.created_at else None,
                                "cover_letter": app.cover_letter
                            }
                            for app in applications
                        ]
                    }
                close_db_session(db)
            except Exception as e:
                print(f"Database error fetching applications: {e}")
                if 'db' in locals():
                    close_db_session(db)
        
        # Fallback to empty array
        return {"applications": []}
        
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch applications: {str(e)}")

@app.get("/validations")
async def get_validations(request: Request):
    """
    Get user's job validations
    """
    try:
        # Get auth token
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Authentication required")
        
        token = auth_header.split(" ")[1]
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        user_email = payload.get("email")
        
        if DATABASE_AVAILABLE:
            try:
                db = get_db_session()
                if not db:
                    raise HTTPException(status_code=503, detail="Database not available")
                user = db.query(User).filter(User.email == user_email).first()
                
                if user:
                    validations = db.query(JobValidation).filter(JobValidation.user_id == user.id).order_by(JobValidation.created_at.desc()).all()
                    close_db_session(db)
                    return {
                        "validations": [
                            {
                                "id": val.id,
                                "job_title": val.job_title,
                                "company": val.company,
                                "location": val.location,
                                "ghost_score": val.ghost_score,
                                "is_valid": val.is_valid,
                                "created_at": val.created_at.isoformat() if val.created_at else None,
                                "company_match": val.company_match,
                                "career_page_url": val.career_page_url,
                                "applicant_count": val.applicant_count,
                                "has_hired_indicator": val.has_hired_indicator,
                                "is_expired": val.is_expired
                            }
                            for val in validations
                        ]
                    }
                close_db_session(db)
            except Exception as e:
                print(f"Database error fetching validations: {e}")
                if 'db' in locals():
                    close_db_session(db)
        
        # Fallback to empty array
        return {"validations": []}
        
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch validations: {str(e)}")

@app.get("/validation/{validation_id}")
async def get_validation_details(validation_id: int, request: Request):
    """
    Get detailed information about a specific validation
    """
    try:
        # Get auth token
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Authentication required")
        
        token = auth_header.split(" ")[1]
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        user_email = payload.get("email")
        
        if DATABASE_AVAILABLE:
            try:
                db = get_db_session()
                if not db:
                    raise HTTPException(status_code=503, detail="Database not available")
                user = db.query(User).filter(User.email == user_email).first()
                
                if user:
                    validation = db.query(JobValidation).filter(
                        JobValidation.id == validation_id,
                        JobValidation.user_id == user.id
                    ).first()
                    
                    if validation:
                        # Parse the validation data to get additional details
                        validation_data = {}
                        if validation.validation_data:
                            try:
                                validation_data = json.loads(validation.validation_data)
                            except:
                                pass
                        
                        close_db_session(db)
                        return {
                            "id": validation.id,
                            "job_title": validation.job_title,
                            "company": validation.company,
                            "location": validation.location,
                            "ghost_score": validation.ghost_score,
                            "is_valid": validation.is_valid,
                            "created_at": validation.created_at.isoformat() if validation.created_at else None,
                            "company_match": validation.company_match,
                            "career_page_url": validation.career_page_url,
                            "job_url": validation.job_url,
                            "description": validation.description,
                            "applicant_count": validation.applicant_count,
                            "has_hired_indicator": validation.has_hired_indicator,
                            "is_expired": validation.is_expired,
                            "career_page_details": validation_data.get("careerPageDetails"),
                            "custom_ai_prediction": validation_data.get("customAIPrediction")
                        }
                    else:
                        close_db_session(db)
                        raise HTTPException(status_code=404, detail="Validation not found")
                close_db_session(db)
            except Exception as e:
                print(f"Database error fetching validation details: {e}")
                if 'db' in locals():
                    close_db_session(db)
        
        raise HTTPException(status_code=404, detail="Validation not found")
        
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch validation details: {str(e)}")

# Job search endpoint
@app.post("/search-jobs")
async def search_jobs(request: JobSearchRequest, client_request: Request):
    """Search for jobs across multiple platforms and verify authenticity"""
    if not job_search_service:
        raise HTTPException(status_code=503, detail="Job search service not available")
    
    try:
        # Check for authentication token
        auth_header = client_request.headers.get("Authorization")
        user_email = None
        is_trial = False
        validations_remaining = None
        
        if auth_header and auth_header.startswith("Bearer "):
            try:
                token = auth_header.split(" ")[1]
                payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
                user_email = payload.get("email")
                is_trial = payload.get("trial", False)
            except jwt.ExpiredSignatureError:
                raise HTTPException(status_code=401, detail="Token expired")
            except jwt.InvalidTokenError:
                raise HTTPException(status_code=401, detail="Invalid token")
        
        # Check trial limits from database
        if DATABASE_AVAILABLE and user_email and is_trial:
            try:
                db = get_db_session()
                if not db:
                    raise HTTPException(status_code=503, detail="Database not available")
                user = db.query(User).filter(User.email == user_email).first()
                if user and user.is_trial:
                    validations_remaining = user.validations_remaining
                    if validations_remaining <= 0:
                        close_db_session(db)
                        raise HTTPException(status_code=403, detail="Trial searches exhausted. Please upgrade to continue.")
                close_db_session(db)
            except HTTPException:
                raise
            except Exception as e:
                print(f"Error checking trial limits: {e}")
                if 'db' in locals():
                    close_db_session(db)
        
        # Convert request to dict for search
        search_request = {
            "job_title": request.job_title,
            "location": request.location,
            "skills": request.skills,
            "company": request.company,
            "remote_only": request.remote_only,
            "experience_level": request.experience_level
        }
        
        # Search for jobs
        search_results = await job_search_service.search_jobs(search_request)
        
        # Update trial usage if applicable
        if DATABASE_AVAILABLE and user_email and is_trial:
            try:
                db = get_db_session()
                if db:
                    user = db.query(User).filter(User.email == user_email).first()
                    if user and user.is_trial:
                        user.validations_remaining = max(0, user.validations_remaining - 1)
                        db.commit()
                        validations_remaining = user.validations_remaining
                    close_db_session(db)
            except Exception as e:
                print(f"Error updating trial usage: {e}")
        
        return {
            "success": True,
            "jobs": search_results,
            "total_results": len(search_results),
            "search_criteria": search_request,
            "validations_remaining": validations_remaining,
            "is_trial": is_trial
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in job search: {e}")
        raise HTTPException(status_code=500, detail=f"Job search failed: {str(e)}")

# Job verification endpoint (for individual job verification)
@app.post("/verify-job")
async def verify_job(request: dict, client_request: Request):
    """Verify a specific job posting's authenticity"""
    if not job_search_service:
        raise HTTPException(status_code=503, detail="Job search service not available")
    
    try:
        job_data = {
            "job_id": request.get("job_id"),
            "title": request.get("title"),
            "company": request.get("company"),
            "location": request.get("location"),
            "job_url": request.get("job_url")
        }
        
        if not all([job_data["title"], job_data["company"]]):
            raise HTTPException(status_code=400, detail="Job title and company are required")
        
        # Verify the job
        verification_result = await job_search_service._verify_single_job(job_data)
        
        return {
            "success": True,
            "job_data": job_data,
            "verification_result": verification_result
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in job verification: {e}")
        raise HTTPException(status_code=500, detail=f"Job verification failed: {str(e)}")

# ============================================================================
# EMPLOYER ENDPOINTS
# ============================================================================

@app.post("/employer/register")
async def register_employer(request: dict):
    """Register a new employer/company"""
    try:
        required_fields = ["company_name", "email", "password"]
        for field in required_fields:
            if not request.get(field):
                raise HTTPException(status_code=400, detail=f"Missing required field: {field}")
        
        result = employer_service.register_employer(request)
        
        if result["success"]:
            return result
        else:
            raise HTTPException(status_code=400, detail=result["error"])
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in employer registration: {e}")
        raise HTTPException(status_code=500, detail=f"Employer registration failed: {str(e)}")

@app.post("/employer/login")
async def login_employer(request: dict):
    """Login employer"""
    try:
        if not request.get("email") or not request.get("password"):
            raise HTTPException(status_code=400, detail="Email and password are required")
        
        result = employer_service.login_employer(request["email"], request["password"])
        
        if result["success"]:
            return result
        else:
            raise HTTPException(status_code=401, detail=result["error"])
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in employer login: {e}")
        raise HTTPException(status_code=500, detail=f"Employer login failed: {str(e)}")

@app.post("/employer/jobs")
async def create_job_posting(request: dict, req: Request):
    """Create a new job posting"""
    try:
        authorization = req.headers.get("Authorization")
        if not authorization:
            raise HTTPException(status_code=401, detail="Authorization header required")
        
        # Verify employer token
        token = authorization.replace("Bearer ", "")
        employer_data = employer_service.verify_employer_token(token)
        
        if not employer_data:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        
        employer_id = employer_data["employer_id"]
        
        required_fields = ["title", "description", "location", "job_type", "experience_level"]
        for field in required_fields:
            if not request.get(field):
                raise HTTPException(status_code=400, detail=f"Missing required field: {field}")
        
        result = employer_service.create_job_posting(employer_id, request)
        
        if result["success"]:
            # Start background task to analyze new job for notifications
            background_tasks = BackgroundTasks()
            background_tasks.add_task(
                process_job_for_notifications,
                result["job"], # Pass the job posting data
                get_db_session() # Pass the database session
            )
            return result
        else:
            raise HTTPException(status_code=400, detail=result["error"])
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in job posting creation: {e}")
        raise HTTPException(status_code=500, detail=f"Job posting creation failed: {str(e)}")

@app.get("/employer/jobs")
async def get_employer_jobs(req: Request):
    """Get all jobs for an employer"""
    try:
        authorization = req.headers.get("Authorization")
        if not authorization:
            raise HTTPException(status_code=401, detail="Authorization header required")
        
        # Verify employer token
        token = authorization.replace("Bearer ", "")
        employer_data = employer_service.verify_employer_token(token)
        
        if not employer_data:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        
        employer_id = employer_data["employer_id"]
        
        result = employer_service.get_employer_jobs(employer_id)
        
        if result["success"]:
            return result
        else:
            raise HTTPException(status_code=400, detail=result["error"])
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error getting employer jobs: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get employer jobs: {str(e)}")

@app.get("/employer/jobs/{job_id}/applications")
async def get_job_applications(job_id: int, req: Request):
    """Get applications for a specific job"""
    try:
        authorization = req.headers.get("Authorization")
        if not authorization:
            raise HTTPException(status_code=401, detail="Authorization header required")
        
        # Verify employer token
        token = authorization.replace("Bearer ", "")
        employer_data = employer_service.verify_employer_token(token)
        
        if not employer_data:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        
        employer_id = employer_data["employer_id"]
        
        result = employer_service.get_job_applications(job_id, employer_id)
        
        if result["success"]:
            return result
        else:
            raise HTTPException(status_code=400, detail=result["error"])
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error getting job applications: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get job applications: {str(e)}")

@app.put("/employer/applications/{application_id}")
async def update_application_status(application_id: int, request: dict, req: Request):
    """Update application status"""
    try:
        authorization = req.headers.get("Authorization")
        if not authorization:
            raise HTTPException(status_code=401, detail="Authorization header required")
        
        # Verify employer token
        token = authorization.replace("Bearer ", "")
        employer_data = employer_service.verify_employer_token(token)
        
        if not employer_data:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        
        employer_id = employer_data["employer_id"]
        status = request.get("status")
        notes = request.get("notes")
        
        if not status:
            raise HTTPException(status_code=400, detail="Status is required")
        
        result = employer_service.update_application_status(application_id, employer_id, status, notes)
        
        if result["success"]:
            return result
        else:
            raise HTTPException(status_code=400, detail=result["error"])
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error updating application status: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to update application status: {str(e)}")

@app.get("/employer/pricing-plans")
async def get_pricing_plans():
    """Get available pricing plans for employers"""
    try:
        result = employer_service.get_pricing_plans()
        
        if result["success"]:
            return result
        else:
            raise HTTPException(status_code=400, detail=result["error"])
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error getting pricing plans: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get pricing plans: {str(e)}")

# ============================================================================
# JOB VERIFICATION ENDPOINTS
# ============================================================================

@app.post("/employer/jobs/{job_id}/verify")
async def verify_job_posting(job_id: int, req: Request):
    """Verify a job posting using AI validation"""
    try:
        authorization = req.headers.get("Authorization")
        if not authorization:
            raise HTTPException(status_code=401, detail="Authorization header required")
        
        # Verify employer token
        token = authorization.replace("Bearer ", "")
        employer_data = employer_service.verify_employer_token(token)
        
        if not employer_data:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        
        employer_id = employer_data["employer_id"]
        
        # Verify the job belongs to this employer
        db = get_db_session()
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        job_posting = db.query(JobPosting).filter(
            JobPosting.id == job_id,
            JobPosting.employer_id == employer_id
        ).first()
        
        if not job_posting:
            close_db_session(db)
            raise HTTPException(status_code=404, detail="Job posting not found or unauthorized")
        
        close_db_session(db)
        
        # Perform AI verification
        result = await job_verification_service.verify_job_posting(job_id)
        
        if result["success"]:
            return result
        else:
            raise HTTPException(status_code=400, detail=result["error"])
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in job verification: {e}")
        raise HTTPException(status_code=500, detail=f"Job verification failed: {str(e)}")

@app.get("/employer/jobs/{job_id}/verification")
async def get_job_verification_history(job_id: int, req: Request):
    """Get verification history for a job posting"""
    try:
        authorization = req.headers.get("Authorization")
        if not authorization:
            raise HTTPException(status_code=401, detail="Authorization header required")
        
        # Verify employer token
        token = authorization.replace("Bearer ", "")
        employer_data = employer_service.verify_employer_token(token)
        
        if not employer_data:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        
        employer_id = employer_data["employer_id"]
        
        # Verify the job belongs to this employer
        db = get_db_session()
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        job_posting = db.query(JobPosting).filter(
            JobPosting.id == job_id,
            JobPosting.employer_id == employer_id
        ).first()
        
        if not job_posting:
            close_db_session(db)
            raise HTTPException(status_code=404, detail="Job posting not found or unauthorized")
        
        close_db_session(db)
        
        # Get verification history
        result = await job_verification_service.get_job_verification_history(job_id)
        
        if result["success"]:
            return result
        else:
            raise HTTPException(status_code=400, detail=result["error"])
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error getting verification history: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get verification history: {str(e)}")

@app.put("/employer/jobs/{job_id}/fill")
async def mark_job_as_filled(job_id: int, req: Request):
    """Mark a job as filled and remove it from active listings"""
    try:
        authorization = req.headers.get("Authorization")
        if not authorization:
            raise HTTPException(status_code=401, detail="Authorization header required")
        
        # Verify employer token
        token = authorization.replace("Bearer ", "")
        employer_data = employer_service.verify_employer_token(token)
        
        if not employer_data:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        
        employer_id = employer_data["employer_id"]
        
        # Mark job as filled
        result = await job_verification_service.mark_job_as_filled(job_id, employer_id)
        
        if result["success"]:
            return result
        else:
            raise HTTPException(status_code=400, detail=result["error"])
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error marking job as filled: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to mark job as filled: {str(e)}")

@app.get("/employer/verification-stats")
async def get_verification_stats(req: Request):
    """Get verification statistics for an employer"""
    try:
        authorization = req.headers.get("Authorization")
        if not authorization:
            raise HTTPException(status_code=401, detail="Authorization header required")
        
        # Verify employer token
        token = authorization.replace("Bearer ", "")
        employer_data = employer_service.verify_employer_token(token)
        
        if not employer_data:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        
        employer_id = employer_data["employer_id"]
        
        # Get verification stats
        result = await job_verification_service.get_verification_stats(employer_id)
        
        if result["success"]:
            return result
        else:
            raise HTTPException(status_code=400, detail=result["error"])
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error getting verification stats: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get verification stats: {str(e)}")

# ============================================================================
# JOB SEEKER ENDPOINTS
# ============================================================================

@app.get("/jobs")
async def get_all_jobs(
    page: int = 1,
    limit: int = 20,
    location: Optional[str] = None,
    job_type: Optional[str] = None,
    experience_level: Optional[str] = None
):
    """Get all active and verified job postings (for job seekers)"""
    try:
        db = get_db_session()
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        # Build query - only show active, verified jobs that are not filled
        query = db.query(JobPosting).filter(
            JobPosting.is_active == True,
            JobPosting.is_verified == True,
            JobPosting.is_filled == False
        )
        
        if location:
            query = query.filter(JobPosting.location.ilike(f"%{location}%"))
        if job_type:
            query = query.filter(JobPosting.job_type == job_type)
        if experience_level:
            query = query.filter(JobPosting.experience_level == experience_level)
        
        # Pagination
        total = query.count()
        jobs = query.offset((page - 1) * limit).limit(limit).all()
        
        job_list = []
        for job in jobs:
            # Get employer info
            employer = db.query(Employer).filter(Employer.id == job.employer_id).first()
            
            job_list.append({
                "id": job.id,
                "title": job.title,
                "description": job.description[:200] + "..." if len(job.description) > 200 else job.description,
                "requirements": job.requirements,
                "location": job.location,
                "job_type": job.job_type,
                "experience_level": job.experience_level,
                "salary_range": job.salary_range,
                "benefits": job.benefits,
                "is_verified": job.is_verified,
                "verification_score": job.verification_score,
                "applications_count": job.applications_count,
                "views_count": job.views_count,
                "created_at": job.created_at.isoformat() if job.created_at else None,
                "employer": {
                    "company_name": employer.company_name if employer else "Unknown Company",
                    "industry": employer.industry if employer else None,
                    "company_size": employer.company_size if employer else None,
                    "location": employer.location if employer else None,
                    "website": employer.website if employer else None
                } if employer else None
            })
        
        close_db_session(db)
        
        return {
            "success": True,
            "jobs": job_list,
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": (total + limit - 1) // limit
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error getting all jobs: {e}")
        if 'db' in locals():
            close_db_session(db)
        raise HTTPException(status_code=500, detail=f"Failed to get jobs: {str(e)}")

@app.post("/jobs/{job_id}/apply")
async def apply_to_job(job_id: int, request: dict):
    """Apply to a job posting"""
    try:
        required_fields = ["applicant_name", "applicant_email"]
        for field in required_fields:
            if not request.get(field):
                raise HTTPException(status_code=400, detail=f"Missing required field: {field}")
        
        db = get_db_session()
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        # Check if job exists and is active
        job = db.query(JobPosting).filter(
            JobPosting.id == job_id,
            JobPosting.is_active == True
        ).first()
        
        if not job:
            close_db_session(db)
            raise HTTPException(status_code=404, detail="Job not found or inactive")
        
        # Check if already applied
        existing_application = db.query(JobApplication).filter(
            JobApplication.job_posting_id == job_id,
            JobApplication.applicant_email == request["applicant_email"]
        ).first()
        
        if existing_application:
            close_db_session(db)
            raise HTTPException(status_code=400, detail="Already applied to this job")
        
        # Create application
        new_application = JobApplication(
            job_posting_id=job_id,
            applicant_name=request["applicant_name"],
            applicant_email=request["applicant_email"],
            resume_url=request.get("resume_url"),
            cover_letter=request.get("cover_letter")
        )
        
        db.add(new_application)
        
        # Update job application count
        job.applications_count += 1
        
        db.commit()
        close_db_session(db)
        
        return {
            "success": True,
            "application_id": new_application.id,
            "message": "Application submitted successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error applying to job: {e}")
        if 'db' in locals():
            close_db_session(db)
        raise HTTPException(status_code=500, detail=f"Failed to submit application: {str(e)}")

# Job Application Endpoints (for job seekers)
@app.post("/jobs/{job_id}/apply")
async def apply_for_job(
    job_id: int,
    application_data: JobApplicationCreate,
    req: Request
):
    """Apply for a job posting"""
    try:
        result = job_application_service.apply_for_job({
            "job_posting_id": job_id,
            "applicant_email": application_data.applicant_email,
            "applicant_name": application_data.applicant_name,
            "resume_url": application_data.resume_url,
            "cover_letter": application_data.cover_letter
        })
        return result
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/jobs/{job_id}/save")
async def save_job(
    job_id: int,
    save_data: SavedJobCreate,
    req: Request
):
    """Save a job for later viewing"""
    try:
        result = job_application_service.save_job({
            "job_posting_id": job_id,
            "user_email": save_data.user_email,
            "notes": save_data.notes
        })
        return result
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/jobs/saved/{user_email}")
async def get_saved_jobs(user_email: str, req: Request):
    """Get all saved jobs for a user"""
    try:
        result = job_application_service.get_saved_jobs(user_email)
        return result
    except Exception as e:
        return {"success": False, "error": str(e)}

# Employer Application Management Endpoints
@app.get("/employer/jobs/{job_id}/applications")
async def get_job_applications(
    job_id: int,
    req: Request
):
    """Get all applications for a specific job (employer only)"""
    try:
        # Extract employer ID from JWT token
        authorization = req.headers.get("Authorization")
        if not authorization or not authorization.startswith("Bearer "):
            return {"success": False, "error": "Authorization header required"}
        
        token = authorization.split(" ")[1]
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        employer_id = payload.get("employer_id")
        
        if not employer_id:
            return {"success": False, "error": "Invalid token"}
        
        result = job_application_service.get_applications_for_job(job_id, employer_id)
        return result
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.put("/employer/applications/{application_id}/status")
async def update_application_status(
    application_id: int,
    status_data: dict,
    req: Request
):
    """Update application status (employer only)"""
    try:
        # Extract employer ID from JWT token
        authorization = req.headers.get("Authorization")
        if not authorization or not authorization.startswith("Bearer "):
            return {"success": False, "error": "Authorization header required"}
        
        token = authorization.split(" ")[1]
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        employer_id = payload.get("employer_id")
        
        if not employer_id:
            return {"success": False, "error": "Invalid token"}
        
        result = job_application_service.update_application_status(
            application_id, 
            employer_id, 
            status_data.get("status"), 
            status_data.get("notes")
        )
        return result
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/employer/applications/{application_id}/vet")
async def vet_candidate(
    application_id: int,
    req: Request
):
    """AI-based candidate vetting (premium tier only)"""
    try:
        # Extract employer ID from JWT token
        authorization = req.headers.get("Authorization")
        if not authorization or not authorization.startswith("Bearer "):
            return {"success": False, "error": "Authorization header required"}
        
        token = authorization.split(" ")[1]
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        employer_id = payload.get("employer_id")
        
        if not employer_id:
            return {"success": False, "error": "Invalid token"}
        
        result = job_application_service.vet_candidate(application_id, employer_id)
        return result
    except Exception as e:
        return {"success": False, "error": str(e)}

# Job Reposting Endpoints
@app.post("/employer/jobs/{job_id}/repost")
async def repost_job(
    job_id: int,
    repost_data: JobRepostCreate,
    req: Request
):
    """Repost a previously filled or closed job with required reason"""
    try:
        # Extract employer ID from JWT token
        authorization = req.headers.get("Authorization")
        if not authorization or not authorization.startswith("Bearer "):
            return {"success": False, "error": "Authorization header required"}
        
        token = authorization.split(" ")[1]
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        employer_id = payload.get("employer_id")
        
        if not employer_id:
            return {"success": False, "error": "Invalid token"}
        
        result = job_repost_service.repost_job({
            "job_posting_id": job_id,
            "reason": repost_data.reason
        }, employer_id)
        return result
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/employer/jobs/{job_id}/repost-history")
async def get_job_repost_history(
    job_id: int,
    req: Request
):
    """Get repost history for a specific job (employer only)"""
    try:
        # Extract employer ID from JWT token
        authorization = req.headers.get("Authorization")
        if not authorization or not authorization.startswith("Bearer "):
            return {"success": False, "error": "Authorization header required"}
        
        token = authorization.split(" ")[1]
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        employer_id = payload.get("employer_id")
        
        if not employer_id:
            return {"success": False, "error": "Invalid token"}
        
        result = job_repost_service.get_repost_history(job_id, employer_id)
        return result
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/employer/repost-history")
async def get_all_repost_history(req: Request):
    """Get repost history for all jobs of an employer"""
    try:
        # Extract employer ID from JWT token
        authorization = req.headers.get("Authorization")
        if not authorization or not authorization.startswith("Bearer "):
            return {"success": False, "error": "Authorization header required"}
        
        token = authorization.split(" ")[1]
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        employer_id = payload.get("employer_id")
        
        if not employer_id:
            return {"success": False, "error": "Invalid token"}
        
        result = job_repost_service.get_all_repost_history(employer_id)
        return result
    except Exception as e:
        return {"success": False, "error": str(e)}

# Subscription Tier Endpoints
@app.get("/subscription-tiers")
async def get_subscription_tiers():
    """Get all available subscription tiers"""
    try:
        db = SessionLocal()
        tiers = db.query(SubscriptionTier).all()
        
        return {
            "success": True,
            "tiers": [
                {
                    "id": tier.id,
                    "name": tier.name,
                    "description": tier.description,
                    "price_per_month": tier.price_per_month,
                    "job_posting_limit": tier.job_posting_limit,
                    "ai_candidate_vetting": tier.ai_candidate_vetting,
                    "advanced_analytics": tier.advanced_analytics,
                    "priority_support": tier.priority_support
                }
                for tier in tiers
            ]
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        db.close()

@app.post("/employer/subscription")
async def create_employer_subscription(request: dict):
    """Create a new subscription for an employer after payment completion"""
    try:
        required_fields = ["employer_id", "tier_name"]
        for field in required_fields:
            if not request.get(field):
                raise HTTPException(status_code=400, detail=f"Missing required field: {field}")
        
        result = employer_service.create_subscription(
            employer_id=request["employer_id"],
            tier_name=request["tier_name"],
            duration_months=request.get("duration_months", 1)
        )
        
        if result["success"]:
            return result
        else:
            raise HTTPException(status_code=400, detail=result["error"])
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error creating employer subscription: {e}")
        raise HTTPException(status_code=500, detail=f"Subscription creation failed: {str(e)}")

@app.get("/employer/subscription")
async def get_employer_subscription(req: Request):
    """Get subscription information for the authenticated employer"""
    try:
        authorization = req.headers.get("Authorization")
        if not authorization:
            raise HTTPException(status_code=401, detail="Authorization header required")
        
        # Verify employer token
        token = authorization.replace("Bearer ", "")
        employer_data = employer_service.verify_employer_token(token)
        
        if not employer_data:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        
        employer_id = employer_data["employer_id"]
        result = employer_service.get_subscription_info(employer_id)
        
        return result
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error getting employer subscription: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get subscription info: {str(e)}")

@app.post("/stripe/webhook")
async def stripe_webhook(request: Request):
    """Handle Stripe webhooks for payment events"""
    try:
        # Get the raw body
        body = await request.body()
        signature = request.headers.get("stripe-signature")
        
        if not signature:
            raise HTTPException(status_code=400, detail="Missing stripe-signature header")
        
        # Verify webhook signature (you should set STRIPE_WEBHOOK_SECRET in your .env)
        webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET")
        if not webhook_secret:
            print("Warning: STRIPE_WEBHOOK_SECRET not set, skipping signature verification")
            # In production, you should always verify the signature
            # For now, we'll proceed without verification for development
        
        try:
            import stripe
            if webhook_secret:
                event = stripe.Webhook.construct_event(body, signature, webhook_secret)
            else:
                # Parse the event manually for development
                import json
                event = json.loads(body)
        except Exception as e:
            print(f"Webhook signature verification failed: {e}")
            raise HTTPException(status_code=400, detail="Invalid webhook signature")
        
        # Handle the event
        if event["type"] == "checkout.session.completed":
            session = event["data"]["object"]
            
            # Extract metadata
            metadata = session.get("metadata", {})
            employer_id = metadata.get("employer_id")
            subscription_plan = metadata.get("subscription_plan")
            
            if employer_id and subscription_plan:
                try:
                    # Create subscription for the employer
                    result = employer_service.create_subscription(
                        employer_id=int(employer_id),
                        tier_name=subscription_plan,
                        duration_months=1
                    )
                    
                    if result["success"]:
                        print(f"Subscription created successfully for employer {employer_id}: {result}")
                    else:
                        print(f"Failed to create subscription for employer {employer_id}: {result['error']}")
                        
                except Exception as e:
                    print(f"Error creating subscription: {e}")
            else:
                print(f"Missing metadata in webhook: employer_id={employer_id}, subscription_plan={subscription_plan}")
        
        elif event["type"] == "invoice.payment_succeeded":
            # Handle recurring payment success
            invoice = event["data"]["object"]
            # You can add logic here to extend existing subscriptions
            print(f"Invoice payment succeeded: {invoice['id']}")
        
        elif event["type"] == "invoice.payment_failed":
            # Handle payment failure
            invoice = event["data"]["object"]
            # You can add logic here to handle failed payments
            print(f"Invoice payment failed: {invoice['id']}")
        
        return {"success": True, "message": "Webhook processed successfully"}
        
    except Exception as e:
        print(f"Webhook error: {e}")
        raise HTTPException(status_code=500, detail=f"Webhook processing failed: {str(e)}")

# Development/Testing endpoints
@app.get("/test/subscription-status/{employer_id}")
async def test_subscription_status(employer_id: int):
    """Test endpoint to check subscription status for development"""
    try:
        result = employer_service._check_subscription_status(employer_id)
        return {
            "employer_id": employer_id,
            "subscription_status": result
        }
    except Exception as e:
        return {"error": str(e)}

@app.get("/test/env")
async def test_env():
    """Test endpoint to check environment variables"""
    return {
        "stripe_secret_key": os.getenv("STRIPE_SECRET_KEY", "Not found")[:20] + "..." if os.getenv("STRIPE_SECRET_KEY") else "Not found",
        "stripe_publishable_key": os.getenv("STRIPE_PUBLISHABLE_KEY", "Not found")[:20] + "..." if os.getenv("STRIPE_PUBLISHABLE_KEY") else "Not found",
        "jwt_secret": os.getenv("JWT_SECRET", "Not found")[:20] + "..." if os.getenv("JWT_SECRET") else "Not found",
        "env_file_loaded": "Yes" if os.getenv("STRIPE_SECRET_KEY") else "No"
    }

@app.get("/test/verify-payment/{session_id}")
async def test_verify_payment(session_id: str):
    """Test endpoint to verify a payment session manually"""
    try:
        payment_service = get_payment_service()
        
        # Retrieve the session from Stripe
        session = payment_service.stripe.checkout.Session.retrieve(session_id)
        
        return {
            "session_id": session_id,
            "payment_status": session.payment_status,
            "status": session.status,
            "metadata": session.metadata,
            "customer_email": session.customer_details.email if session.customer_details else None,
            "amount_total": session.amount_total,
            "currency": session.currency
        }
        
    except Exception as e:
        return {"error": str(e)}

# Job Seeker Registration
@app.post("/job-seeker/register")
async def register_job_seeker(
    request: dict,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    try:
        # Check if email already exists
        existing_job_seeker = db.query(JobSeeker).filter(JobSeeker.email == request["email"]).first()
        if existing_job_seeker:
            raise HTTPException(status_code=400, detail="Email already registered")
        
        # Hash password
        hashed_password = pwd_context.hash(request["password"])
        
        # Create job seeker
        job_seeker = JobSeeker(
            first_name=request["first_name"],
            last_name=request["last_name"],
            email=request["email"],
            password=hashed_password,
            phone=request.get("phone"),
            current_role=request.get("current_role"),
            years_experience=request.get("years_experience"),
            skills=request.get("skills"),
            desired_salary=request.get("desired_salary"),
            preferred_location=request.get("preferred_location"),
            subscription_status="pending",  # Will be activated after payment
            created_at=datetime.utcnow()
        )
        
        db.add(job_seeker)
        db.commit()
        db.refresh(job_seeker)
        
        # Start background task to analyze existing jobs for this job seeker
        background_tasks.add_task(
            analyze_existing_jobs_for_job_seeker,
            job_seeker.id,
            db
        )
        
        return {
            "success": True,
            "message": "Job seeker registered successfully",
            "job_seeker_id": job_seeker.id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")

# Background task to analyze existing jobs for new job seeker
async def analyze_existing_jobs_for_job_seeker(job_seeker_id: int, db: Session):
    """Analyze existing jobs and send initial recommendations to new job seeker"""
    try:
        # Get the job seeker
        job_seeker = db.query(JobSeeker).filter(JobSeeker.id == job_seeker_id).first()
        if not job_seeker:
            return
        
        # Convert to dict format
        job_seeker_dict = {
            'id': job_seeker.id,
            'email': job_seeker.email,
            'first_name': job_seeker.first_name,
            'last_name': job_seeker.last_name,
            'current_role': job_seeker.current_role,
            'years_experience': job_seeker.years_experience,
            'skills': job_seeker.skills,
            'desired_salary': job_seeker.desired_salary,
            'preferred_location': job_seeker.preferred_location
        }
        
        # Get recent job postings (last 30 days)
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        recent_jobs = db.query(JobPosting).filter(
            JobPosting.created_at >= thirty_days_ago
        ).limit(20).all()
        
        # Convert to dict format
        job_dicts = []
        for job in recent_jobs:
            job_dicts.append({
                'id': job.id,
                'title': job.job_title,
                'company': job.company_name,
                'location': job.job_location,
                'salary': job.salary_range,
                'type': job.job_type,
                'description': job.job_description,
                'requirements': job.requirements,
                'created_at': job.created_at.isoformat() if job.created_at else None
            })
        
        # Process with AI notification service
        result = await ai_notification_service.process_new_job_posting(
            {'title': 'Welcome to JobFinder AI'},  # Placeholder
            [job_seeker_dict]
        )
        
        print(f"Initial job analysis for new job seeker completed: {result}")
        
    except Exception as e:
        print(f"Error analyzing existing jobs for new job seeker: {e}")

# Job Seeker Login
@app.post("/job-seeker/login")
async def login_job_seeker(request: dict, db: Session = Depends(get_db)):
    try:
        # Find job seeker by email
        job_seeker = db.query(JobSeeker).filter(JobSeeker.email == request["email"]).first()
        if not job_seeker:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # Verify password
        if not pwd_context.verify(request["password"], job_seeker.password):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # Check subscription status
        if job_seeker.subscription_status != "active":
            raise HTTPException(
                status_code=403, 
                detail="Premium subscription required. Please subscribe to access job features."
            )
        
        # Generate JWT token
        token_data = {
            "sub": str(job_seeker.id),
            "email": job_seeker.email,
            "user_type": "job-seeker",
            "exp": datetime.utcnow() + timedelta(seconds=JWT_EXPIRATION)
        }
        token = jwt.encode(token_data, JWT_SECRET, algorithm=JWT_ALGORITHM)
        
        return {
            "success": True,
            "token": token,
            "user": {
                "id": job_seeker.id,
                "email": job_seeker.email,
                "first_name": job_seeker.first_name,
                "last_name": job_seeker.last_name,
                "current_role": job_seeker.current_role,
                "subscription_status": job_seeker.subscription_status
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Login failed: {str(e)}")

# Get Job Seeker Profile
@app.get("/job-seeker/profile/{job_seeker_id}")
async def get_job_seeker_profile(
    job_seeker_id: int,
    db: Session = Depends(get_db)
):
    try:
        job_seeker = db.query(JobSeeker).filter(JobSeeker.id == job_seeker_id).first()
        if not job_seeker:
            raise HTTPException(status_code=404, detail="Job seeker not found")
        
        return {
            "success": True,
            "job_seeker": {
                "id": job_seeker.id,
                "email": job_seeker.email,
                "first_name": job_seeker.first_name,
                "last_name": job_seeker.last_name,
                "phone": job_seeker.phone,
                "current_role": job_seeker.current_role,
                "years_experience": job_seeker.years_experience,
                "skills": job_seeker.skills,
                "desired_salary": job_seeker.desired_salary,
                "preferred_location": job_seeker.preferred_location,
                "subscription_status": job_seeker.subscription_status,
                "created_at": job_seeker.created_at.isoformat() if job_seeker.created_at else None
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get profile: {str(e)}")

# Update Job Seeker Profile
@app.put("/job-seeker/profile/{job_seeker_id}")
async def update_job_seeker_profile(
    job_seeker_id: int,
    request: dict,
    db: Session = Depends(get_db)
):
    try:
        job_seeker = db.query(JobSeeker).filter(JobSeeker.id == job_seeker_id).first()
        if not job_seeker:
            raise HTTPException(status_code=404, detail="Job seeker not found")
        
        # Update fields
        updateable_fields = [
            'first_name', 'last_name', 'phone', 'current_role', 
            'years_experience', 'skills', 'desired_salary', 'preferred_location'
        ]
        
        for field in updateable_fields:
            if field in request:
                setattr(job_seeker, field, request[field])
        
        job_seeker.updated_at = datetime.utcnow()
        db.commit()
        
        return {
            "success": True,
            "message": "Profile updated successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Profile update failed: {str(e)}")

# Get Matching Jobs for Job Seeker
@app.get("/job-seeker/jobs/matching/{job_seeker_id}")
async def get_matching_jobs(
    job_seeker_id: int,
    db: Session = Depends(get_db)
):
    try:
        job_seeker = db.query(JobSeeker).filter(JobSeeker.id == job_seeker_id).first()
        if not job_seeker:
            raise HTTPException(status_code=404, detail="Job seeker not found")
        
        # Get recent job postings
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        recent_jobs = db.query(JobPosting).filter(
            JobPosting.created_at >= thirty_days_ago
        ).limit(50).all()
        
        # Convert to dict format for AI analysis
        job_dicts = []
        for job in recent_jobs:
            job_dicts.append({
                'id': job.id,
                'title': job.job_title,
                'company': job.company_name,
                'location': job.job_location,
                'salary': job.salary_range,
                'type': job.job_type,
                'description': job.job_description,
                'requirements': job.requirements,
                'created_at': job.created_at.isoformat() if job.created_at else None
            })
        
        job_seeker_dict = {
            'id': job_seeker.id,
            'email': job_seeker.email,
            'first_name': job_seeker.first_name,
            'last_name': job_seeker.last_name,
            'current_role': job_seeker.current_role,
            'years_experience': job_seeker.years_experience,
            'skills': job_seeker.skills,
            'desired_salary': job_seeker.desired_salary,
            'preferred_location': job_seeker.preferred_location
        }
        
        # Get AI-powered job matches
        matching_jobs = []
        for job in job_dicts:
            # Analyze job requirements
            job_analysis = await ai_notification_service.job_matcher.analyze_job_requirements(job)
            
            # Calculate match score
            match_score = await ai_notification_service.job_matcher.calculate_match_score(
                job_analysis, 
                job_seeker_dict
            )
            
            if match_score >= 50:  # Only include jobs with 50%+ match
                matching_jobs.append({
                    **job,
                    'match_score': match_score,
                    'ai_analysis': job_analysis
                })
        
        # Sort by match score (highest first)
        matching_jobs.sort(key=lambda x: x['match_score'], reverse=True)
        
        return {
            "success": True,
            "matching_jobs": matching_jobs[:20],  # Return top 20 matches
            "total_jobs_analyzed": len(job_dicts),
            "total_matches": len(matching_jobs)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get matching jobs: {str(e)}")

# Manual trigger for AI job processing (for testing)
@app.post("/admin/trigger-job-notifications")
async def trigger_job_notifications(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Admin endpoint to manually trigger job notification processing"""
    try:
        # Get recent job postings
        recent_jobs = db.query(JobPosting).filter(
            JobPosting.created_at >= datetime.utcnow() - timedelta(days=7)
        ).limit(10).all()
        
        # Convert to dict format
        job_dicts = []
        for job in recent_jobs:
            job_dicts.append({
                'id': job.id,
                'title': job.job_title,
                'company': job.company_name,
                'location': job.job_location,
                'salary': job.salary_range,
                'type': job.job_type,
                'description': job.job_description,
                'requirements': job.requirements,
                'created_at': job.created_at.isoformat() if job.created_at else None
            })
        
        # Get all premium job seekers
        job_seekers = db.query(JobSeeker).filter(JobSeeker.subscription_status == "active").all()
        
        job_seeker_dicts = []
        for js in job_seekers:
            job_seeker_dicts.append({
                'id': js.id,
                'email': js.email,
                'first_name': js.first_name,
                'last_name': js.last_name,
                'current_role': js.current_role,
                'years_experience': js.years_experience,
                'skills': js.skills,
                'desired_salary': js.desired_salary,
                'preferred_location': js.preferred_location
            })
        
        # Process each job
        results = []
        for job in job_dicts:
            result = await ai_notification_service.process_new_job_posting(
                job, 
                job_seeker_dicts
            )
            results.append(result)
        
        return {
            "success": True,
            "message": f"Processed {len(job_dicts)} jobs for {len(job_seeker_dicts)} job seekers",
            "results": results
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to trigger notifications: {str(e)}")

# In-memory rate limiting (in production, use Redis)
search_attempts = defaultdict(list)
IP_RATE_LIMIT = 5  # Max searches per IP per hour
IP_BLOCK_DURATION = 3600  # 1 hour in seconds

@app.post("/track-job-search")
async def track_job_search(request: Request):
    """
    Track job search usage to enforce freemium restrictions
    Uses multiple identifiers to prevent easy bypassing
    """
    try:
        # Get client information
        client_ip = request.client.host
        user_agent = request.headers.get("user-agent", "")
        
        # Rate limiting check
        current_time = time.time()
        if client_ip in search_attempts:
            # Remove old attempts
            search_attempts[client_ip] = [
                attempt_time for attempt_time in search_attempts[client_ip]
                if current_time - attempt_time < IP_BLOCK_DURATION
            ]
            
            # Check if IP is rate limited
            if len(search_attempts[client_ip]) >= IP_RATE_LIMIT:
                return {
                    "success": False,
                    "message": "Rate limit exceeded. Too many search attempts from this location.",
                    "search_count": len(search_attempts[client_ip]),
                    "requires_premium": True,
                    "rate_limited": True
                }
        
        # Record this attempt
        search_attempts[client_ip].append(current_time)
        
        # Get request body
        body = await request.json()
        email = body.get("email", "")
        device_id = body.get("device_id", "")
        session_id = body.get("session_id", "")
        
        # Generate a unique fingerprint from multiple sources
        fingerprint_data = {
            "ip": client_ip,
            "user_agent": user_agent,
            "email": email,
            "device_id": device_id,
            "session_id": session_id
        }
        
        # Create a hash of the fingerprint
        fingerprint_hash = hashlib.sha256(
            str(sorted(fingerprint_data.items())).encode()
        ).hexdigest()
        
        # Check if this fingerprint has already searched
        db = get_db_session()
        if not db:
            raise HTTPException(status_code=500, detail="Database connection failed")
        
        try:
            # Check existing searches for this fingerprint
            existing_search = db.query(JobSearch).filter(
                JobSearch.fingerprint_hash == fingerprint_hash
            ).first()
            
            if existing_search:
                # User has already searched with this fingerprint
                return {
                    "success": False,
                    "message": "Free search limit reached",
                    "search_count": 1,
                    "requires_premium": True
                }
            
            # Check if user has a premium subscription
            if email:
                user = db.query(User).filter(User.email == email).first()
                if user and user.subscription_status == "active":
                    # Premium user - unlimited searches
                    return {
                        "success": True,
                        "message": "Premium user - unlimited searches",
                        "search_count": 0,
                        "requires_premium": False
                    }
            
            # Check total searches from this IP (additional protection)
            ip_search_count = db.query(JobSearch).filter(
                JobSearch.client_ip == client_ip
            ).count()
            
            if ip_search_count >= 3:  # Allow max 3 searches per IP
                return {
                    "success": False,
                    "message": "Too many searches from this location",
                    "search_count": ip_search_count,
                    "requires_premium": True
                }
            
            # Check for suspicious patterns (same user agent from different IPs)
            if user_agent:
                similar_searches = db.query(JobSearch).filter(
                    JobSearch.user_agent == user_agent,
                    JobSearch.client_ip != client_ip
                ).count()
                
                if similar_searches >= 5:  # Suspicious if same user agent from 5+ different IPs
                    return {
                        "success": False,
                        "message": "Suspicious activity detected",
                        "search_count": similar_searches,
                        "requires_premium": True
                    }
            
            # Record the search
            new_search = JobSearch(
                fingerprint_hash=fingerprint_hash,
                client_ip=client_ip,
                user_agent=user_agent,
                email=email,
                device_id=device_id,
                session_id=session_id,
                search_timestamp=datetime.utcnow()
            )
            
            db.add(new_search)
            db.commit()
            
            return {
                "success": True,
                "message": "Search tracked successfully",
                "search_count": 1,
                "requires_premium": False
            }
            
        finally:
            close_db_session(db)
            
    except Exception as e:
        print(f"Error tracking job search: {e}")
        raise HTTPException(status_code=500, detail="Failed to track search")

@app.post("/check-trial-status")
async def check_trial_status(request: Request):
    """Check if user can perform a free job search"""
    try:
        # Extract client information for fingerprinting
        client_ip = request.client.host if request.client else "unknown"
        user_agent = request.headers.get("user-agent", "")
        
        # Get authorization header
        auth_header = request.headers.get("Authorization")
        user_email = None
        is_trial = False
        
        if auth_header and auth_header.startswith("Bearer "):
            try:
                token = auth_header.split(" ")[1]
                payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
                user_email = payload.get("email")
                is_trial = payload.get("trial", False)
            except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
                pass
        
        # Create device fingerprint
        fingerprint_data = {
            "ip": client_ip,
            "user_agent": user_agent,
            "accept_language": request.headers.get("accept-language", ""),
            "accept_encoding": request.headers.get("accept-encoding", ""),
            "sec_ch_ua": request.headers.get("sec-ch-ua", ""),
            "sec_ch_ua_platform": request.headers.get("sec-ch-ua-platform", ""),
            "sec_ch_ua_mobile": request.headers.get("sec-ch-ua-mobile", "")
        }
        
        fingerprint_hash = hashlib.sha256(
            str(sorted(fingerprint_data.items())).encode()
        ).hexdigest()
        
        if DATABASE_AVAILABLE:
            try:
                db = get_db_session()
                if db:
                    # Check if this fingerprint has already searched
                    existing_search = db.query(JobSearch).filter(
                        JobSearch.fingerprint_hash == fingerprint_hash
                    ).first()
                    
                    if existing_search:
                        close_db_session(db)
                        return {
                            "can_search": False,
                            "message": "Free search already used from this device/browser",
                            "requires_upgrade": True,
                            "trial_exhausted": True
                        }
                    
                    # Check user's trial status if authenticated
                    if user_email and is_trial:
                        user = db.query(User).filter(User.email == user_email).first()
                        if user and user.is_trial:
                            if user.validations_remaining <= 0:
                                close_db_session(db)
                                return {
                                    "can_search": False,
                                    "message": "Trial searches exhausted",
                                    "requires_upgrade": True,
                                    "trial_exhausted": True
                                }
                    
                    close_db_session(db)
                    
                    return {
                        "can_search": True,
                        "message": "Free search available",
                        "requires_upgrade": False,
                        "trial_exhausted": False
                    }
                    
            except Exception as e:
                print(f"Error checking trial status: {e}")
                if 'db' in locals():
                    close_db_session(db)
        
        # Fallback response
        return {
            "can_search": True,
            "message": "Free search available",
            "requires_upgrade": False,
            "trial_exhausted": False
        }
        
    except Exception as e:
        print(f"Error in check-trial-status: {e}")
        raise HTTPException(status_code=500, detail="Failed to check trial status")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 