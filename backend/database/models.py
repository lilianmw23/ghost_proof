try:
    from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Float, ForeignKey
    from sqlalchemy.ext.declarative import declarative_base
    from sqlalchemy.orm import relationship
    from datetime import datetime
    from pydantic import BaseModel
    from typing import Optional
    
    Base = declarative_base()
    
    class User(Base):
        __tablename__ = "users"
        
        id = Column(Integer, primary_key=True, index=True)
        firebase_uid = Column(String, unique=True, index=True, nullable=True)
        email = Column(String, unique=True, index=True)
        name = Column(String, nullable=True)
        password_hash = Column(String, nullable=True)  # For trial users
        password_reset_token = Column(String, nullable=True)
        password_reset_expires_at = Column(DateTime, nullable=True)
        is_trial = Column(Boolean, default=True)
        trial_expires_at = Column(DateTime, nullable=True)
        validations_remaining = Column(Integer, default=5)  # For trial users
        created_at = Column(DateTime, default=datetime.utcnow)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
        
        # Relationships
        job_validations = relationship("JobValidation", back_populates="user")
        applications = relationship("Application", back_populates="user")
    
    class JobValidation(Base):
        __tablename__ = "job_validations"
        
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
        job_url = Column(String, nullable=True)
        job_title = Column(String, nullable=True)
        company = Column(String, nullable=True)
        location = Column(String, nullable=True)
        description = Column(Text, nullable=True)
        ghost_score = Column(Integer, nullable=True)
        is_valid = Column(Boolean, nullable=True)
        company_match = Column(Boolean, nullable=True)
        career_page_url = Column(String, nullable=True)  # Store the company's career page URL
        applicant_count = Column(Integer, nullable=True)
        has_hired_indicator = Column(Boolean, nullable=True)
        is_expired = Column(Boolean, nullable=True)
        validation_data = Column(Text, nullable=True)
        custom_ai_prediction = Column(Text, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=True)
        
        # Relationships
        user = relationship("User", back_populates="job_validations")
        applications = relationship("Application", back_populates="validation")
    
    class Application(Base):
        __tablename__ = "applications"
        
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
        validation_id = Column(Integer, ForeignKey("job_validations.id"), nullable=True)
        resume_filename = Column(String, nullable=True)
        cover_letter = Column(Text, nullable=True)
        application_status = Column(String, default="pending")  # pending, submitted, accepted, rejected
        applied_at = Column(DateTime, default=datetime.utcnow)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
        
        # Relationships
        user = relationship("User", back_populates="applications")
        validation = relationship("JobValidation", back_populates="applications")
    
    class Payment(Base):
        __tablename__ = "payments"
        
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
        stripe_payment_intent_id = Column(String, unique=True, nullable=True)
        amount = Column(Integer, nullable=True)  # Amount in cents
        currency = Column(String, default="usd")
        status = Column(String, default="pending")  # pending, succeeded, failed
        plan_type = Column(String, nullable=True)  # basic, premium, enterprise
        created_at = Column(DateTime, default=datetime.utcnow)

except ImportError as e:
    print(f"SQLAlchemy models not available: {e}")
    # Fallback classes if SQLAlchemy is not available
    class Base:
        pass
    
    class User:
        pass
    
    class JobValidation:
        pass
    
    class Application:
        pass
    
    class Payment:
        pass 

# New models for job board functionality
class Employer(Base):
    __tablename__ = "employers"
    
    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String, index=True)  # Removed unique=True to allow multiple employers from same company
    email = Column(String, unique=True, index=True)
    password_hash = Column(String)
    company_description = Column(Text)
    industry = Column(String)
    company_size = Column(String)
    website = Column(String)
    location = Column(String)
    logo_url = Column(String)
    is_verified = Column(Boolean, default=False)
    subscription_plan = Column(String, default="basic")
    subscription_expires_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    job_postings = relationship("JobPosting", back_populates="employer")

class JobPosting(Base):
    __tablename__ = "job_postings"
    
    id = Column(Integer, primary_key=True, index=True)
    employer_id = Column(Integer, ForeignKey("employers.id"))
    title = Column(String, index=True)
    description = Column(Text)
    location = Column(String)
    job_type = Column(String)  # full-time, part-time, contract, etc.
    experience_level = Column(String)  # entry, mid, senior, etc.
    salary_range = Column(String, nullable=True)
    requirements = Column(Text, nullable=True)
    benefits = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)  # NEW: AI verification status
    verification_score = Column(Float, default=0.0)  # NEW: AI confidence score
    verification_details = Column(Text, nullable=True)  # NEW: AI verification details
    is_filled = Column(Boolean, default=False)  # NEW: Job filled status
    filled_date = Column(DateTime, nullable=True)  # NEW: When job was filled
    applications_count = Column(Integer, default=0)
    views_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    employer = relationship("Employer", back_populates="job_postings")
    applications = relationship("JobApplication", back_populates="job_posting")

class JobApplication(Base):
    __tablename__ = "job_applications"
    
    id = Column(Integer, primary_key=True, index=True)
    job_posting_id = Column(Integer, ForeignKey("job_postings.id"))
    job_seeker_id = Column(Integer, ForeignKey("job_seekers.id"))
    applicant_email = Column(String, index=True)
    applicant_name = Column(String)
    resume_url = Column(String)
    cover_letter = Column(Text)
    status = Column(String, default="pending")  # pending, reviewed, shortlisted, rejected, hired
    applied_at = Column(DateTime, default=datetime.utcnow)
    reviewed_at = Column(DateTime)
    notes = Column(Text)
    
    # Relationships
    job_posting = relationship("JobPosting", back_populates="applications")
    job_seeker = relationship("JobSeeker", back_populates="job_applications")

class SavedJob(Base):
    __tablename__ = "saved_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    job_posting_id = Column(Integer, ForeignKey("job_postings.id"))
    job_seeker_id = Column(Integer, ForeignKey("job_seekers.id"))
    user_email = Column(String, index=True)
    saved_at = Column(DateTime, default=datetime.utcnow)
    notes = Column(Text, nullable=True)
    
    # Relationships
    job_posting = relationship("JobPosting")
    job_seeker = relationship("JobSeeker", back_populates="saved_jobs")

class JobRepostHistory(Base):
    __tablename__ = "job_repost_history"
    
    id = Column(Integer, primary_key=True, index=True)
    job_posting_id = Column(Integer, ForeignKey("job_postings.id"))
    reposted_at = Column(DateTime, default=datetime.utcnow)
    reason = Column(Text, nullable=False)  # Required reason for reposting
    reposted_by = Column(String)  # Employer email
    previous_status = Column(String)  # What the job status was before reposting
    
    # Relationships
    job_posting = relationship("JobPosting")

class SubscriptionTier(Base):
    __tablename__ = "subscription_tiers"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True)  # "Basic", "Premium"
    description = Column(Text)
    price_per_month = Column(Float)
    job_posting_limit = Column(Integer)
    ai_candidate_vetting = Column(Boolean, default=False)  # Premium feature
    advanced_analytics = Column(Boolean, default=False)  # Premium feature
    priority_support = Column(Boolean, default=False)  # Premium feature
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    subscriptions = relationship("EmployerSubscription", back_populates="tier")

class EmployerSubscription(Base):
    __tablename__ = "employer_subscriptions"
    
    id = Column(Integer, primary_key=True, index=True)
    employer_id = Column(Integer, ForeignKey("employers.id"))
    tier_id = Column(Integer, ForeignKey("subscription_tiers.id"))
    start_date = Column(DateTime, default=datetime.utcnow)
    end_date = Column(DateTime)
    is_active = Column(Boolean, default=True)
    auto_renew = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    employer = relationship("Employer")
    tier = relationship("SubscriptionTier", back_populates="subscriptions")

class CandidateVetting(Base):
    __tablename__ = "candidate_vettings"
    
    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("job_applications.id"))
    vetting_score = Column(Float)
    ai_analysis = Column(Text)
    strengths = Column(Text)
    weaknesses = Column(Text)
    recommendations = Column(Text)
    vetting_date = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    application = relationship("JobApplication")

class PricingPlan(Base):
    __tablename__ = "pricing_plans"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True)
    price = Column(Float)  # in dollars
    currency = Column(String, default="USD")
    job_posts_limit = Column(Integer)
    featured_jobs_limit = Column(Integer)
    duration_days = Column(Integer)
    is_active = Column(Boolean, default=True)
    features = Column(Text)  # JSON string of features

class JobVerification(Base):
    __tablename__ = "job_verifications"
    
    id = Column(Integer, primary_key=True, index=True)
    job_posting_id = Column(Integer, ForeignKey("job_postings.id"))
    verification_date = Column(DateTime, default=datetime.utcnow)
    verification_score = Column(Float)
    verification_status = Column(String)  # verified, suspicious, rejected
    ai_analysis = Column(Text)  # Detailed AI analysis
    red_flags = Column(Text, nullable=True)  # Any red flags found
    legitimacy_indicators = Column(Text, nullable=True)  # Positive indicators
    recommendations = Column(Text, nullable=True)  # AI recommendations
    verification_method = Column(String)  # deep_research, logo_validation, etc.
    
    # Relationships
    job_posting = relationship("JobPosting")

class JobSeeker(Base):
    __tablename__ = "job_seekers"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    phone = Column(String)
    current_role = Column(String)
    years_experience = Column(String)
    skills = Column(Text)  # Comma-separated skills
    desired_salary = Column(String)
    preferred_location = Column(String)
    subscription_status = Column(String, default="pending")  # pending, active, cancelled
    resume_url = Column(String)
    cover_letter_template = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    saved_jobs = relationship("SavedJob", back_populates="job_seeker")
    job_applications = relationship("JobApplication", back_populates="job_seeker")

class JobSearch(Base):
    __tablename__ = "job_searches"
    
    id = Column(Integer, primary_key=True, index=True)
    fingerprint_hash = Column(String, unique=True, index=True, nullable=False)
    client_ip = Column(String, index=True, nullable=False)
    user_agent = Column(String, nullable=True)
    email = Column(String, nullable=True)
    device_id = Column(String, nullable=True)
    session_id = Column(String, nullable=True)
    search_timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Additional tracking fields
    country = Column(String, nullable=True)
    city = Column(String, nullable=True)
    timezone = Column(String, nullable=True)

# Pydantic models for API requests/responses
class EmployerCreate(BaseModel):
    company_name: str
    email: str
    password: str
    company_description: Optional[str] = None
    industry: Optional[str] = None
    company_size: Optional[str] = None
    website: Optional[str] = None
    location: Optional[str] = None

class EmployerLogin(BaseModel):
    email: str
    password: str

class JobPostingCreate(BaseModel):
    title: str
    description: str
    location: str
    job_type: str
    experience_level: str
    salary_range: Optional[str] = None
    requirements: Optional[str] = None
    benefits: Optional[str] = None

class JobPostingResponse(BaseModel):
    id: int
    title: str
    description: str
    location: str
    job_type: str
    experience_level: str
    salary_range: Optional[str]
    requirements: Optional[str]
    benefits: Optional[str]
    is_active: bool
    is_verified: bool
    verification_score: float
    is_filled: bool
    applications_count: int
    views_count: int
    created_at: datetime
    employer: dict  # Basic employer info
    
    class Config:
        from_attributes = True

class JobPostingUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    requirements: Optional[str] = None
    location: Optional[str] = None
    job_type: Optional[str] = None
    experience_level: Optional[str] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    salary_currency: Optional[str] = None
    is_featured: Optional[bool] = None
    is_active: Optional[bool] = None
    expires_at: Optional[datetime] = None
    
# Pydantic models for API responses
class JobApplicationCreate(BaseModel):
    job_posting_id: int
    applicant_email: str
    applicant_name: str
    resume_url: Optional[str] = None
    cover_letter: Optional[str] = None

class PricingPlanResponse(BaseModel):
    id: int
    name: str
    price: float
    currency: str
    job_posts_limit: int
    featured_jobs_limit: int
    duration_days: int
    features: str 



class JobApplicationResponse(BaseModel):
    id: int
    job_posting_id: int
    applicant_email: str
    applicant_name: str
    resume_url: Optional[str]
    cover_letter: Optional[str]
    status: str
    applied_at: datetime
    reviewed_at: Optional[datetime]
    notes: Optional[str]
    
    class Config:
        from_attributes = True

class SavedJobCreate(BaseModel):
    job_posting_id: int
    user_email: str
    notes: Optional[str] = None

class SavedJobResponse(BaseModel):
    id: int
    job_posting_id: int
    user_email: str
    saved_at: datetime
    notes: Optional[str]
    job_posting: JobPostingResponse
    
    class Config:
        from_attributes = True

class JobRepostCreate(BaseModel):
    job_posting_id: int
    reason: str  # Required reason for reposting

class JobRepostResponse(BaseModel):
    id: int
    job_posting_id: int
    reposted_at: datetime
    reason: str
    reposted_by: str
    previous_status: str
    
    class Config:
        from_attributes = True

class SubscriptionTierResponse(BaseModel):
    id: int
    name: str
    description: str
    price_per_month: float
    job_posting_limit: int
    ai_candidate_vetting: bool
    advanced_analytics: bool
    priority_support: bool
    
    class Config:
        from_attributes = True

class CandidateVettingResponse(BaseModel):
    id: int
    application_id: int
    vetting_score: float
    ai_analysis: str
    strengths: str
    weaknesses: str
    recommendations: str
    vetting_date: datetime
    
    class Config:
        from_attributes = True 