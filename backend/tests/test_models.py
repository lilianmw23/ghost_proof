"""
Unit tests for database models
"""
import pytest
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from database.models import (
    User, JobSeeker, Employer, JobPosting, JobApplication, 
    SavedJob, JobValidation, Payment, SubscriptionTier, 
    EmployerSubscription, JobSearch
)

class TestUserModel:
    """Test User model"""
    
    def test_user_creation(self, db_session: Session):
        """Test creating a user"""
        user = User(
            email="test@example.com",
            name="Test User",
            is_trial=True,
            validations_remaining=5
        )
        
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
        
        assert user.id is not None
        assert user.email == "test@example.com"
        assert user.name == "Test User"
        assert user.is_trial is True
        assert user.validations_remaining == 5
        assert user.created_at is not None
    
    def test_user_unique_email(self, db_session: Session):
        """Test that email must be unique"""
        user1 = User(email="test@example.com", name="User 1")
        user2 = User(email="test@example.com", name="User 2")
        
        db_session.add(user1)
        db_session.commit()
        
        with pytest.raises(Exception):  # Should raise integrity error
            db_session.add(user2)
            db_session.commit()

class TestJobSeekerModel:
    """Test JobSeeker model"""
    
    def test_job_seeker_creation(self, db_session: Session):
        """Test creating a job seeker"""
        job_seeker = JobSeeker(
            email="seeker@example.com",
            password="hashed_password",
            first_name="John",
            last_name="Doe",
            phone="+1234567890",
            current_role="Software Engineer",
            years_experience="3-5",
            skills="Python, JavaScript, React",
            desired_salary="80000",
            preferred_location="San Francisco, CA",
            subscription_status="pending"
        )
        
        db_session.add(job_seeker)
        db_session.commit()
        db_session.refresh(job_seeker)
        
        assert job_seeker.id is not None
        assert job_seeker.email == "seeker@example.com"
        assert job_seeker.first_name == "John"
        assert job_seeker.last_name == "Doe"
        assert job_seeker.subscription_status == "pending"
        assert job_seeker.created_at is not None
    
    def test_job_seeker_relationships(self, db_session: Session):
        """Test job seeker relationships"""
        # Create job seeker
        job_seeker = JobSeeker(
            email="seeker@example.com",
            password="hashed_password",
            first_name="John",
            last_name="Doe"
        )
        db_session.add(job_seeker)
        db_session.commit()
        
        # Create job posting
        job_posting = JobPosting(
            job_title="Software Engineer",
            company_name="Test Company",
            job_location="San Francisco, CA",
            job_description="Test job description",
            requirements="Python, JavaScript",
            salary_range="80000-100000",
            job_type="Full-time",
            experience_level="Mid-level"
        )
        db_session.add(job_posting)
        db_session.commit()
        
        # Create saved job
        saved_job = SavedJob(
            job_posting_id=job_posting.id,
            job_seeker_id=job_seeker.id,
            user_email=job_seeker.email
        )
        db_session.add(saved_job)
        db_session.commit()
        
        # Test relationships
        assert len(job_seeker.saved_jobs) == 1
        assert job_seeker.saved_jobs[0].job_posting_id == job_posting.id

class TestEmployerModel:
    """Test Employer model"""
    
    def test_employer_creation(self, db_session: Session):
        """Test creating an employer"""
        employer = Employer(
            email="employer@example.com",
            password="hashed_password",
            company_name="Test Company Inc",
            company_description="A test company",
            industry="Technology",
            company_size="50-100",
            website="https://testcompany.com",
            location="San Francisco, CA"
        )
        
        db_session.add(employer)
        db_session.commit()
        db_session.refresh(employer)
        
        assert employer.id is not None
        assert employer.email == "employer@example.com"
        assert employer.company_name == "Test Company Inc"
        assert employer.industry == "Technology"
        assert employer.created_at is not None

class TestJobPostingModel:
    """Test JobPosting model"""
    
    def test_job_posting_creation(self, db_session: Session):
        """Test creating a job posting"""
        job_posting = JobPosting(
            job_title="Senior Software Engineer",
            company_name="Test Company",
            job_location="San Francisco, CA",
            job_description="We are looking for a senior engineer...",
            requirements="5+ years experience, Python, JavaScript",
            salary_range="120000-150000",
            job_type="Full-time",
            experience_level="Senior",
            is_active=True,
            is_verified=False,
            verification_score=0.0
        )
        
        db_session.add(job_posting)
        db_session.commit()
        db_session.refresh(job_posting)
        
        assert job_posting.id is not None
        assert job_posting.job_title == "Senior Software Engineer"
        assert job_posting.is_active is True
        assert job_posting.is_verified is False
        assert job_posting.created_at is not None

class TestJobApplicationModel:
    """Test JobApplication model"""
    
    def test_job_application_creation(self, db_session: Session):
        """Test creating a job application"""
        # Create job seeker and job posting first
        job_seeker = JobSeeker(
            email="applicant@example.com",
            password="hashed_password",
            first_name="Jane",
            last_name="Smith"
        )
        db_session.add(job_seeker)
        
        job_posting = JobPosting(
            job_title="Software Engineer",
            company_name="Test Company",
            job_location="San Francisco, CA",
            job_description="Test job",
            requirements="Python",
            salary_range="80000-100000",
            job_type="Full-time",
            experience_level="Mid-level"
        )
        db_session.add(job_posting)
        db_session.commit()
        
        # Create application
        application = JobApplication(
            job_posting_id=job_posting.id,
            job_seeker_id=job_seeker.id,
            applicant_email=job_seeker.email,
            applicant_name="Jane Smith",
            resume_url="https://example.com/resume.pdf",
            cover_letter="I am interested in this position...",
            status="pending"
        )
        
        db_session.add(application)
        db_session.commit()
        db_session.refresh(application)
        
        assert application.id is not None
        assert application.status == "pending"
        assert application.applied_at is not None

class TestJobSearchModel:
    """Test JobSearch model for fingerprinting"""
    
    def test_job_search_creation(self, db_session: Session):
        """Test creating a job search record"""
        job_search = JobSearch(
            fingerprint_hash="test_hash_12345",
            client_ip="127.0.0.1",
            user_agent="Mozilla/5.0 Test Browser",
            email="test@example.com",
            device_id="device_123",
            session_id="session_456",
            country="US",
            city="San Francisco",
            timezone="America/Los_Angeles"
        )
        
        db_session.add(job_search)
        db_session.commit()
        db_session.refresh(job_search)
        
        assert job_search.id is not None
        assert job_search.fingerprint_hash == "test_hash_12345"
        assert job_search.client_ip == "127.0.0.1"
        assert job_search.search_timestamp is not None
    
    def test_job_search_unique_fingerprint(self, db_session: Session):
        """Test that fingerprint hash must be unique"""
        search1 = JobSearch(
            fingerprint_hash="unique_hash_1",
            client_ip="127.0.0.1"
        )
        search2 = JobSearch(
            fingerprint_hash="unique_hash_1",  # Same hash
            client_ip="127.0.0.2"
        )
        
        db_session.add(search1)
        db_session.commit()
        
        with pytest.raises(Exception):  # Should raise integrity error
            db_session.add(search2)
            db_session.commit()

class TestSubscriptionModels:
    """Test subscription-related models"""
    
    def test_subscription_tier_creation(self, db_session: Session):
        """Test creating a subscription tier"""
        tier = SubscriptionTier(
            name="Premium",
            description="Premium features for employers",
            price_per_month=79.99,
            job_posting_limit=50,
            ai_candidate_vetting=True,
            advanced_analytics=True,
            priority_support=True
        )
        
        db_session.add(tier)
        db_session.commit()
        db_session.refresh(tier)
        
        assert tier.id is not None
        assert tier.name == "Premium"
        assert tier.price_per_month == 79.99
        assert tier.ai_candidate_vetting is True
    
    def test_employer_subscription_creation(self, db_session: Session):
        """Test creating an employer subscription"""
        # Create employer and tier first
        employer = Employer(
            email="employer@example.com",
            password="hashed_password",
            company_name="Test Company"
        )
        db_session.add(employer)
        
        tier = SubscriptionTier(
            name="Basic",
            description="Basic features",
            price_per_month=29.99,
            job_posting_limit=10
        )
        db_session.add(tier)
        db_session.commit()
        
        # Create subscription
        subscription = EmployerSubscription(
            employer_id=employer.id,
            tier_id=tier.id,
            start_date=datetime.utcnow(),
            end_date=datetime.utcnow() + timedelta(days=30),
            is_active=True,
            auto_renew=True
        )
        
        db_session.add(subscription)
        db_session.commit()
        db_session.refresh(subscription)
        
        assert subscription.id is not None
        assert subscription.is_active is True
        assert subscription.auto_renew is True 