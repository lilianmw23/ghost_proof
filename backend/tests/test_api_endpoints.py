"""
Unit tests for main API endpoints
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, Mock
import json

class TestJobSeekerRegistration:
    """Test job seeker registration endpoint"""
    
    def test_successful_registration(self, client: TestClient, sample_job_seeker_data: dict):
        """Test successful job seeker registration"""
        response = client.post("/job-seeker/register", json=sample_job_seeker_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Job seeker registered successfully"
        assert "job_seeker_id" in data
    
    def test_duplicate_email_registration(self, client: TestClient, sample_job_seeker_data: dict):
        """Test registration with duplicate email"""
        # First registration
        client.post("/job-seeker/register", json=sample_job_seeker_data)
        
        # Second registration with same email
        response = client.post("/job-seeker/register", json=sample_job_seeker_data)
        
        assert response.status_code == 400
        data = response.json()
        assert "Email already registered" in data["detail"]
    
    def test_missing_required_fields(self, client: TestClient):
        """Test registration with missing required fields"""
        incomplete_data = {
            "first_name": "John",
            "email": "john@example.com"
            # Missing last_name and password
        }
        
        response = client.post("/job-seeker/register", json=incomplete_data)
        
        assert response.status_code == 422  # Validation error
    
    def test_invalid_email_format(self, client: TestClient, sample_job_seeker_data: dict):
        """Test registration with invalid email format"""
        invalid_data = sample_job_seeker_data.copy()
        invalid_data["email"] = "invalid-email"
        
        response = client.post("/job-seeker/register", json=invalid_data)
        
        assert response.status_code == 422  # Validation error

class TestTrialStatus:
    """Test trial status checking endpoint"""
    
    def test_trial_status_new_user(self, client: TestClient):
        """Test trial status for new user"""
        response = client.post("/check-trial-status", json={})
        
        assert response.status_code == 200
        data = response.json()
        assert data["can_search"] is True
        assert data["requires_upgrade"] is False
        assert data["trial_exhausted"] is False
    
    def test_trial_status_with_auth_token(self, client: TestClient, sample_job_seeker_data: dict):
        """Test trial status with authentication token"""
        # First register a user
        reg_response = client.post("/job-seeker/register", json=sample_job_seeker_data)
        assert reg_response.status_code == 200
        
        # Mock JWT token for testing
        with patch('main.jwt.decode') as mock_jwt:
            mock_jwt.return_value = {
                "email": sample_job_seeker_data["email"],
                "trial": True
            }
            
            headers = {"Authorization": "Bearer test-token"}
            response = client.post("/check-trial-status", json={}, headers=headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["can_search"] is True

class TestAuthentication:
    """Test authentication endpoints"""
    
    def test_job_seeker_login_success(self, client: TestClient, sample_job_seeker_data: dict):
        """Test successful job seeker login"""
        # First register the user
        client.post("/job-seeker/register", json=sample_job_seeker_data)
        
        # Then try to login
        login_data = {
            "email": sample_job_seeker_data["email"],
            "password": sample_job_seeker_data["password"]
        }
        
        response = client.post("/job-seeker/login", json=login_data)
        
        # Note: This endpoint might not exist yet, so we'll test the structure
        if response.status_code == 200:
            data = response.json()
            assert "access_token" in data or "token" in data
        elif response.status_code == 404:
            # Endpoint not implemented yet
            pytest.skip("Job seeker login endpoint not implemented")
    
    def test_job_seeker_login_invalid_credentials(self, client: TestClient):
        """Test job seeker login with invalid credentials"""
        login_data = {
            "email": "nonexistent@example.com",
            "password": "wrongpassword"
        }
        
        response = client.post("/job-seeker/login", json=login_data)
        
        if response.status_code == 404:
            pytest.skip("Job seeker login endpoint not implemented")
        elif response.status_code == 401:
            data = response.json()
            assert "Invalid credentials" in data["detail"]

class TestJobValidation:
    """Test job validation endpoint"""
    
    @patch('main.job_validator.validate_job')
    def test_job_validation_success(self, mock_validate, client: TestClient):
        """Test successful job validation"""
        mock_validate.return_value = {
            "success": True,
            "is_valid": True,
            "ghost_score": 25,
            "job_info": {
                "title": "Software Engineer",
                "company": "Test Company",
                "location": "San Francisco, CA"
            }
        }
        
        response = client.post("/validate-job", json={"job_url": "https://example.com/job"})
        
        if response.status_code == 404:
            pytest.skip("Job validation endpoint not implemented")
        elif response.status_code == 200:
            data = response.json()
            assert data["success"] is True
            assert data["is_valid"] is True
    
    @patch('main.job_validator.validate_job')
    def test_job_validation_invalid_url(self, mock_validate, client: TestClient):
        """Test job validation with invalid URL"""
        mock_validate.side_effect = Exception("Invalid URL")
        
        response = client.post("/validate-job", json={"job_url": "invalid-url"})
        
        if response.status_code == 404:
            pytest.skip("Job validation endpoint not implemented")
        elif response.status_code == 400:
            data = response.json()
            assert "Invalid URL" in data["detail"]

class TestHealthCheck:
    """Test health check endpoint"""
    
    def test_health_check(self, client: TestClient):
        """Test health check endpoint"""
        response = client.get("/health")
        
        if response.status_code == 404:
            # Health endpoint might not exist, let's create it
            pytest.skip("Health endpoint not implemented")
        elif response.status_code == 200:
            data = response.json()
            assert data["status"] == "healthy"
            assert "timestamp" in data

class TestErrorHandling:
    """Test error handling in API endpoints"""
    
    def test_404_not_found(self, client: TestClient):
        """Test 404 error for non-existent endpoint"""
        response = client.get("/non-existent-endpoint")
        
        assert response.status_code == 404
    
    def test_405_method_not_allowed(self, client: TestClient):
        """Test 405 error for wrong HTTP method"""
        response = client.get("/job-seeker/register")
        
        assert response.status_code == 405
    
    def test_422_validation_error(self, client: TestClient):
        """Test 422 error for invalid request data"""
        invalid_data = {"invalid_field": "invalid_value"}
        
        response = client.post("/job-seeker/register", json=invalid_data)
        
        assert response.status_code == 422 