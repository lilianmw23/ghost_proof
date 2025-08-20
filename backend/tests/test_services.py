"""
Unit tests for backend services
"""
import pytest
from unittest.mock import Mock, patch, AsyncMock
import asyncio
from datetime import datetime

# Import services
from services.ai_notification_service import AIJobMatcher, EmailNotificationService, AIJobNotificationService
from services.job_validator import JobValidator

class TestAIJobMatcher:
    """Test AI Job Matcher service"""
    
    @pytest.fixture
    def job_matcher(self):
        """Create AIJobMatcher instance for testing"""
        return AIJobMatcher()
    
    @pytest.fixture
    def sample_job_posting(self):
        """Sample job posting data"""
        return {
            'title': 'Senior Software Engineer',
            'company': 'Tech Corp',
            'description': 'We are looking for a senior engineer with Python and JavaScript experience.',
            'requirements': '5+ years experience, Python, JavaScript, React'
        }
    
    @pytest.fixture
    def sample_job_seeker_profile(self):
        """Sample job seeker profile"""
        return {
            'current_role': 'Software Engineer',
            'years_experience': '3-5',
            'skills': 'Python, JavaScript, React, Node.js',
            'desired_salary': '80000',
            'preferred_location': 'San Francisco, CA'
        }
    
    @pytest.mark.asyncio
    async def test_analyze_job_requirements_with_openai(self, job_matcher, sample_job_posting, mock_openai_client):
        """Test job requirements analysis with OpenAI"""
        # Mock OpenAI response
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = '''
        {
            "required_skills": ["Python", "JavaScript", "React"],
            "preferred_skills": ["Node.js", "AWS"],
            "experience_level": "senior",
            "job_category": "software_engineering",
            "key_requirements": ["5+ years experience", "Team leadership"],
            "salary_range": "120000-150000",
            "remote_friendly": true,
            "urgency_level": "medium"
        }
        '''
        mock_openai_client.chat.completions.create.return_value = mock_response
        
        # Set OpenAI client
        job_matcher.openai_client = mock_openai_client
        
        result = await job_matcher.analyze_job_requirements(sample_job_posting)
        
        assert result['required_skills'] == ["Python", "JavaScript", "React"]
        assert result['experience_level'] == "senior"
        assert result['job_category'] == "software_engineering"
        assert result['remote_friendly'] is True
    
    @pytest.mark.asyncio
    async def test_analyze_job_requirements_fallback(self, job_matcher, sample_job_posting):
        """Test job requirements analysis fallback when OpenAI is not available"""
        job_matcher.openai_client = None
        
        result = await job_matcher.analyze_job_requirements(sample_job_posting)
        
        assert 'required_skills' in result
        assert 'experience_level' in result
        assert 'job_category' in result
        assert len(result['required_skills']) > 0
    
    @pytest.mark.asyncio
    async def test_calculate_match_score_with_openai(self, job_matcher, sample_job_posting, sample_job_seeker_profile, mock_openai_client):
        """Test match score calculation with OpenAI"""
        # Mock OpenAI response
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = '''
        {
            "match_score": 85,
            "skill_match_percentage": 80,
            "experience_match": "high",
            "salary_alignment": "medium",
            "location_match": true,
            "reasoning": "Strong skill match with good experience alignment"
        }
        '''
        mock_openai_client.chat.completions.create.return_value = mock_response
        
        # Set OpenAI client
        job_matcher.openai_client = mock_openai_client
        
        # Mock job analysis
        job_analysis = {
            'required_skills': ['Python', 'JavaScript'],
            'experience_level': 'senior'
        }
        
        result = await job_matcher.calculate_match_score(job_analysis, sample_job_seeker_profile)
        
        assert result == 85.0
    
    @pytest.mark.asyncio
    async def test_calculate_match_score_fallback(self, job_matcher, sample_job_posting, sample_job_seeker_profile):
        """Test match score calculation fallback when OpenAI is not available"""
        job_matcher.openai_client = None
        
        job_analysis = {
            'required_skills': ['Python', 'JavaScript'],
            'experience_level': 'senior'
        }
        
        result = await job_matcher.calculate_match_score(job_analysis, sample_job_seeker_profile)
        
        assert isinstance(result, float)
        assert 0 <= result <= 100

class TestEmailNotificationService:
    """Test Email Notification Service"""
    
    @pytest.fixture
    def email_service(self):
        """Create EmailNotificationService instance for testing"""
        return EmailNotificationService()
    
    @pytest.fixture
    def sample_job_posting(self):
        """Sample job posting for testing"""
        return {
            'title': 'Software Engineer',
            'company': 'Tech Corp',
            'location': 'San Francisco, CA',
            'salary': '80000-100000',
            'type': 'Full-time'
        }
    
    @pytest.mark.asyncio
    async def test_send_job_notification_success(self, email_service, sample_job_posting, mock_smtp):
        """Test successful job notification email sending"""
        # Mock SMTP configuration
        email_service.smtp_username = "test@example.com"
        email_service.smtp_password = "test_password"
        
        # Mock SMTP methods
        mock_smtp.starttls.return_value = None
        mock_smtp.login.return_value = None
        mock_smtp.send_message.return_value = None
        
        result = await email_service.send_job_notification(
            job_seeker_email="seeker@example.com",
            job_seeker_name="John Doe",
            job_posting=sample_job_posting,
            match_score=85.0,
            job_analysis={'required_skills': ['Python', 'JavaScript']}
        )
        
        assert result is True
        mock_smtp.starttls.assert_called_once()
        mock_smtp.login.assert_called_once()
        mock_smtp.send_message.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_send_job_notification_no_smtp_config(self, email_service, sample_job_posting):
        """Test job notification when SMTP is not configured"""
        email_service.smtp_username = None
        email_service.smtp_password = None
        
        result = await email_service.send_job_notification(
            job_seeker_email="seeker@example.com",
            job_seeker_name="John Doe",
            job_posting=sample_job_posting,
            match_score=85.0,
            job_analysis={'required_skills': ['Python', 'JavaScript']}
        )
        
        assert result is False
    
    def test_generate_email_content(self, email_service, sample_job_posting):
        """Test email content generation"""
        content = email_service._generate_email_content(
            job_seeker_name="John Doe",
            job_posting=sample_job_posting,
            match_score=85.0,
            job_analysis={'required_skills': ['Python', 'JavaScript']}
        )
        
        assert "John Doe" in content
        assert "Software Engineer" in content
        assert "Tech Corp" in content
        assert "85%" in content
        assert "HTML" in content

class TestAIJobNotificationService:
    """Test AI Job Notification Service"""
    
    @pytest.fixture
    def notification_service(self):
        """Create AIJobNotificationService instance for testing"""
        return AIJobNotificationService()
    
    @pytest.fixture
    def sample_job_postings(self):
        """Sample job postings for testing"""
        return [
            {
                'id': 1,
                'title': 'Software Engineer',
                'company': 'Tech Corp',
                'location': 'San Francisco, CA',
                'salary': '80000-100000',
                'type': 'Full-time',
                'description': 'Python developer needed',
                'requirements': 'Python, JavaScript'
            },
            {
                'id': 2,
                'title': 'Data Scientist',
                'company': 'Data Corp',
                'location': 'New York, NY',
                'salary': '100000-120000',
                'type': 'Full-time',
                'description': 'ML engineer needed',
                'requirements': 'Python, Machine Learning'
            }
        ]
    
    @pytest.fixture
    def sample_job_seekers(self):
        """Sample job seekers for testing"""
        return [
            {
                'id': 1,
                'email': 'seeker1@example.com',
                'first_name': 'John',
                'last_name': 'Doe',
                'current_role': 'Software Engineer',
                'years_experience': '3-5',
                'skills': 'Python, JavaScript, React',
                'desired_salary': '80000',
                'preferred_location': 'San Francisco, CA'
            },
            {
                'id': 2,
                'email': 'seeker2@example.com',
                'first_name': 'Jane',
                'last_name': 'Smith',
                'current_role': 'Data Scientist',
                'years_experience': '5+',
                'skills': 'Python, Machine Learning, SQL',
                'desired_salary': '100000',
                'preferred_location': 'New York, NY'
            }
        ]
    
    @pytest.mark.asyncio
    async def test_process_new_job_posting(self, notification_service, sample_job_postings, sample_job_seekers, mock_openai_client):
        """Test processing new job posting with notifications"""
        # Mock the job matcher
        with patch.object(notification_service.job_matcher, 'analyze_job_requirements') as mock_analyze, \
             patch.object(notification_service.job_matcher, 'calculate_match_score') as mock_calculate, \
             patch.object(notification_service.email_service, 'send_job_notification') as mock_send:
            
            # Mock responses
            mock_analyze.return_value = {'required_skills': ['Python', 'JavaScript']}
            mock_calculate.return_value = 85.0
            mock_send.return_value = True
            
            result = await notification_service.process_new_job_posting(
                sample_job_postings[0], 
                sample_job_seekers
            )
            
            assert result['success'] is True
            assert result['job_posting_id'] == 1
            assert result['total_job_seekers'] == 2
            assert result['matching_job_seekers'] > 0
            assert result['notifications_sent'] > 0
    
    @pytest.mark.asyncio
    async def test_send_daily_job_digest(self, notification_service, sample_job_seekers, sample_job_postings, mock_openai_client):
        """Test sending daily job digest"""
        # Mock the job matcher
        with patch.object(notification_service.job_matcher, 'analyze_job_requirements') as mock_analyze, \
             patch.object(notification_service.job_matcher, 'calculate_match_score') as mock_calculate, \
             patch.object(notification_service, '_send_daily_digest_email') as mock_send:
            
            # Mock responses
            mock_analyze.return_value = {'required_skills': ['Python', 'JavaScript']}
            mock_calculate.return_value = 85.0
            mock_send.return_value = True
            
            result = await notification_service.send_daily_job_digest(
                sample_job_seekers, 
                sample_job_postings
            )
            
            assert result['success'] is True
            assert result['total_job_seekers'] == 2
            assert result['jobs_analyzed'] == 2

class TestJobValidator:
    """Test Job Validator service"""
    
    @pytest.fixture
    def job_validator(self):
        """Create JobValidator instance for testing"""
        return JobValidator()
    
    @pytest.fixture
    def sample_job_url(self):
        """Sample job URL for testing"""
        return "https://www.linkedin.com/jobs/view/123456"
    
    @pytest.mark.asyncio
    async def test_validate_job_basic(self, job_validator, sample_job_url):
        """Test basic job validation"""
        # Mock the scraping method to avoid actual web requests
        with patch.object(job_validator, '_scrape_job_info') as mock_scrape:
            mock_scrape.return_value = {
                'title': 'Software Engineer',
                'company': 'Tech Corp',
                'location': 'San Francisco, CA',
                'description': 'We are looking for a software engineer...'
            }
            
            result = await job_validator.validate_job(sample_job_url)
            
            assert result['success'] is True
            assert 'job_info' in result
            assert 'ghost_score' in result
            assert 'is_valid' in result
    
    @pytest.mark.asyncio
    async def test_validate_job_scraping_failure(self, job_validator, sample_job_url):
        """Test job validation when scraping fails"""
        # Mock scraping failure
        with patch.object(job_validator, '_scrape_job_info') as mock_scrape:
            mock_scrape.return_value = None
            
            result = await job_validator.validate_job(sample_job_url)
            
            assert result['success'] is False
            assert result['ghost_score'] == 100
            assert result['is_valid'] is False
    
    def test_extract_basic_info_from_url(self, job_validator):
        """Test extracting basic info from URL when scraping fails"""
        linkedin_url = "https://www.linkedin.com/jobs/search?currentJobId=123456"
        
        result = job_validator._extract_basic_info_from_url(linkedin_url)
        
        assert 'title' in result
        assert 'company' in result
        assert 'location' in result
        assert result['title'] != "Unknown Title"
        assert result['company'] != "Unknown Company"
    
    def test_calculate_ghost_score(self, job_validator):
        """Test ghost score calculation"""
        job_info = {
            'title': 'Software Engineer',
            'company': 'Tech Corp',
            'description': 'We are looking for a software engineer with 5+ years experience...'
        }
        
        company_match = {'found': True, 'career_url': 'https://techcorp.com/careers'}
        linkedin_analysis = {
            'has_hired_indicator': False,
            'applicant_count': 50,
            'is_expired': False
        }
        
        score = job_validator._calculate_ghost_score(job_info, company_match, linkedin_analysis)
        
        assert isinstance(score, int)
        assert 0 <= score <= 100
        assert score < 50  # Should be low for legitimate job 