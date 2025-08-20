"""
Pytest configuration and fixtures for GhostProof AI backend tests
"""
import pytest
import asyncio
from typing import Generator, AsyncGenerator
from unittest.mock import Mock, patch
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

# Import the FastAPI app
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app
from database.database import get_db
from database.models import Base

# Test database configuration
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

# Create test engine
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

# Create test session factory
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="function")
def db_session() -> Generator[Session, None, None]:
    """Create a fresh database session for each test."""
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Create session
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        # Drop tables
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """Create a test client with a fresh database."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()

@pytest.fixture
def mock_openai_client():
    """Mock OpenAI client for testing."""
    with patch('openai.OpenAI') as mock_client:
        mock_instance = Mock()
        mock_client.return_value = mock_instance
        yield mock_instance

@pytest.fixture
def mock_stripe():
    """Mock Stripe for testing."""
    with patch('stripe.PaymentIntent') as mock_payment_intent, \
         patch('stripe.Customer') as mock_customer, \
         patch('stripe.Subscription') as mock_subscription:
        
        yield {
            'payment_intent': mock_payment_intent,
            'customer': mock_customer,
            'subscription': mock_subscription
        }

@pytest.fixture
def sample_job_seeker_data():
    """Sample job seeker data for testing."""
    return {
        "first_name": "John",
        "last_name": "Doe",
        "email": "john.doe@example.com",
        "password": "testpassword123",
        "phone": "+1234567890",
        "current_role": "Software Engineer",
        "years_experience": "3-5",
        "skills": "Python, JavaScript, React",
        "desired_salary": "80000",
        "preferred_location": "San Francisco, CA"
    }

@pytest.fixture
def sample_employer_data():
    """Sample employer data for testing."""
    return {
        "company_name": "Test Company Inc",
        "email": "hr@testcompany.com",
        "password": "testpassword123",
        "company_description": "A test company for testing purposes",
        "industry": "Technology",
        "company_size": "50-100",
        "website": "https://testcompany.com",
        "location": "San Francisco, CA"
    }

@pytest.fixture
def sample_job_posting_data():
    """Sample job posting data for testing."""
    return {
        "title": "Senior Software Engineer",
        "description": "We are looking for a senior software engineer...",
        "location": "San Francisco, CA",
        "job_type": "Full-time",
        "experience_level": "Senior",
        "salary_range": "120000-150000",
        "requirements": "5+ years experience, Python, JavaScript",
        "benefits": "Health insurance, 401k, flexible PTO"
    }

@pytest.fixture
def mock_smtp():
    """Mock SMTP for email testing."""
    with patch('smtplib.SMTP') as mock_smtp:
        mock_instance = Mock()
        mock_smtp.return_value.__enter__.return_value = mock_instance
        yield mock_instance

@pytest.fixture
def mock_playwright():
    """Mock Playwright for web scraping tests."""
    with patch('playwright.async_api.async_playwright') as mock_playwright:
        mock_instance = Mock()
        mock_playwright.return_value.__aenter__.return_value = mock_instance
        yield mock_instance 