"""
Unit tests for fingerprinting and trial management functionality
"""
import pytest
from unittest.mock import Mock, patch
import hashlib
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from database.models import JobSearch, User
from main import check_trial_status

class TestFingerprinting:
    """Test fingerprinting functionality"""
    
    def test_fingerprint_generation(self):
        """Test that fingerprint generation is consistent"""
        # Test data
        client_ip = "127.0.0.1"
        user_agent = "Mozilla/5.0 Test Browser"
        accept_language = "en-US,en;q=0.9"
        accept_encoding = "gzip, deflate, br"
        sec_ch_ua = '"Not_A Brand";v="8", "Chromium";v="120"'
        sec_ch_ua_platform = '"macOS"'
        sec_ch_ua_mobile = '"false"'
        
        # Create fingerprint data
        fingerprint_data = {
            "ip": client_ip,
            "user_agent": user_agent,
            "accept_language": accept_language,
            "accept_encoding": accept_encoding,
            "sec_ch_ua": sec_ch_ua,
            "sec_ch_ua_platform": sec_ch_ua_platform,
            "sec_ch_ua_mobile": sec_ch_ua_mobile
        }
        
        # Generate hash
        fingerprint_hash = hashlib.sha256(
            str(sorted(fingerprint_data.items())).encode()
        ).hexdigest()
        
        # Test that same data produces same hash
        fingerprint_hash2 = hashlib.sha256(
            str(sorted(fingerprint_data.items())).encode()
        ).hexdigest()
        
        assert fingerprint_hash == fingerprint_hash2
        assert len(fingerprint_hash) == 64  # SHA-256 produces 64 character hex string
    
    def test_fingerprint_uniqueness(self):
        """Test that different data produces different hashes"""
        # First fingerprint
        data1 = {
            "ip": "127.0.0.1",
            "user_agent": "Mozilla/5.0 Test Browser"
        }
        hash1 = hashlib.sha256(
            str(sorted(data1.items())).encode()
        ).hexdigest()
        
        # Second fingerprint with different IP
        data2 = {
            "ip": "127.0.0.2",  # Different IP
            "user_agent": "Mozilla/5.0 Test Browser"
        }
        hash2 = hashlib.sha256(
            str(sorted(data2.items())).encode()
        ).hexdigest()
        
        # Third fingerprint with different user agent
        data3 = {
            "ip": "127.0.0.1",
            "user_agent": "Mozilla/5.0 Different Browser"  # Different user agent
        }
        hash3 = hashlib.sha256(
            str(sorted(data3.items())).encode()
        ).hexdigest()
        
        assert hash1 != hash2
        assert hash1 != hash3
        assert hash2 != hash3

class TestJobSearchTracking:
    """Test job search tracking in database"""
    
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
        
        # Should raise an error for duplicate fingerprint
        with pytest.raises(Exception):
            db_session.add(search2)
            db_session.commit()
    
    def test_job_search_tracking_multiple_searches(self, db_session: Session):
        """Test tracking multiple searches from same device"""
        # First search
        search1 = JobSearch(
            fingerprint_hash="device_hash_123",
            client_ip="127.0.0.1",
            user_agent="Mozilla/5.0 Test Browser"
        )
        db_session.add(search1)
        db_session.commit()
        
        # Second search from same device (different session)
        search2 = JobSearch(
            fingerprint_hash="device_hash_123",  # Same device
            client_ip="127.0.0.1",
            user_agent="Mozilla/5.0 Test Browser",
            session_id="different_session"  # Different session
        )
        
        # This should fail due to unique constraint on fingerprint_hash
        with pytest.raises(Exception):
            db_session.add(search2)
            db_session.commit()

class TestTrialStatusChecking:
    """Test trial status checking functionality"""
    
    @patch('main.get_db_session')
    @patch('main.close_db_session')
    def test_trial_status_new_user(self, mock_close_db, mock_get_db, db_session: Session):
        """Test trial status for new user"""
        # Mock database session
        mock_get_db.return_value = db_session
        mock_close_db.return_value = None
        
        # Mock request
        mock_request = Mock()
        mock_request.client.host = "127.0.0.1"
        mock_request.headers = {
            "user-agent": "Mozilla/5.0 Test Browser",
            "accept-language": "en-US,en;q=0.9",
            "accept-encoding": "gzip, deflate, br",
            "sec-ch-ua": '"Not_A Brand";v="8"',
            "sec-ch-ua-platform": '"macOS"',
            "sec-ch-ua-mobile": '"false"'
        }
        
        result = check_trial_status(mock_request)
        
        assert result["can_search"] is True
        assert result["requires_upgrade"] is False
        assert result["trial_exhausted"] is False
        assert "Free search available" in result["message"]
    
    @patch('main.get_db_session')
    @patch('main.close_db_session')
    def test_trial_status_existing_search(self, mock_close_db, mock_get_db, db_session: Session):
        """Test trial status for user who has already searched"""
        # Mock database session
        mock_get_db.return_value = db_session
        mock_close_db.return_value = None
        
        # Create existing search record
        existing_search = JobSearch(
            fingerprint_hash="existing_hash_123",
            client_ip="127.0.0.1",
            user_agent="Mozilla/5.0 Test Browser"
        )
        db_session.add(existing_search)
        db_session.commit()
        
        # Mock request with same fingerprint
        mock_request = Mock()
        mock_request.client.host = "127.0.0.1"
        mock_request.headers = {
            "user-agent": "Mozilla/5.0 Test Browser",
            "accept-language": "en-US,en;q=0.9",
            "accept-encoding": "gzip, deflate, br",
            "sec-ch-ua": '"Not_A Brand";v="8"',
            "sec-ch-ua-platform": '"macOS"',
            "sec-ch-ua-mobile": '"false"'
        }
        
        result = check_trial_status(mock_request)
        
        assert result["can_search"] is False
        assert result["requires_upgrade"] is True
        assert result["trial_exhausted"] is True
        assert "already used" in result["message"]
    
    @patch('main.get_db_session')
    @patch('main.close_db_session')
    def test_trial_status_with_auth_token(self, mock_close_db, mock_get_db, db_session: Session):
        """Test trial status with authentication token"""
        # Mock database session
        mock_get_db.return_value = db_session
        mock_close_db.return_value = None
        
        # Create user
        user = User(
            email="test@example.com",
            name="Test User",
            is_trial=True,
            validations_remaining=3
        )
        db_session.add(user)
        db_session.commit()
        
        # Mock request with auth token
        mock_request = Mock()
        mock_request.client.host = "127.0.0.1"
        mock_request.headers = {
            "user-agent": "Mozilla/5.0 Test Browser",
            "accept-language": "en-US,en;q=0.9",
            "accept-encoding": "gzip, deflate, br",
            "sec-ch-ua": '"Not_A Brand";v="8"',
            "sec-ch-ua-platform": '"macOS"',
            "sec-ch-ua-mobile": '"false"',
            "authorization": "Bearer valid_token_123"
        }
        
        # Mock JWT decode
        with patch('main.jwt.decode') as mock_jwt:
            mock_jwt.return_value = {
                "email": "test@example.com",
                "trial": True
            }
            
            result = check_trial_status(mock_request)
            
            assert result["can_search"] is True
            assert result["requires_upgrade"] is False
            assert result["trial_exhausted"] is False
    
    @patch('main.get_db_session')
    @patch('main.close_db_session')
    def test_trial_status_exhausted_validations(self, mock_close_db, mock_get_db, db_session: Session):
        """Test trial status when user has exhausted validations"""
        # Mock database session
        mock_get_db.return_value = db_session
        mock_close_db.return_value = None
        
        # Create user with no validations remaining
        user = User(
            email="test@example.com",
            name="Test User",
            is_trial=True,
            validations_remaining=0
        )
        db_session.add(user)
        db_session.commit()
        
        # Mock request with auth token
        mock_request = Mock()
        mock_request.client.host = "127.0.0.1"
        mock_request.headers = {
            "user-agent": "Mozilla/5.0 Test Browser",
            "accept-language": "en-US,en;q=0.9",
            "accept-encoding": "gzip, deflate, br",
            "sec-ch-ua": '"Not_A Brand";v="8"',
            "sec-ch-ua-platform": '"macOS"',
            "sec-ch-ua-mobile": '"false"',
            "authorization": "Bearer valid_token_123"
        }
        
        # Mock JWT decode
        with patch('main.jwt.decode') as mock_jwt:
            mock_jwt.return_value = {
                "email": "test@example.com",
                "trial": True
            }
            
            result = check_trial_status(mock_request)
            
            assert result["can_search"] is False
            assert result["requires_upgrade"] is True
            assert result["trial_exhausted"] is True
            assert "exhausted" in result["message"]

class TestFingerprintingBypassPrevention:
    """Test prevention of fingerprinting bypass attempts"""
    
    def test_different_browsers_same_device(self, db_session: Session):
        """Test that different browsers on same device are tracked separately"""
        # First search with Chrome
        search1 = JobSearch(
            fingerprint_hash="chrome_hash_123",
            client_ip="127.0.0.1",
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        db_session.add(search1)
        db_session.commit()
        
        # Second search with Firefox (different user agent = different fingerprint)
        search2 = JobSearch(
            fingerprint_hash="firefox_hash_456",
            client_ip="127.0.0.1",  # Same IP
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:120.0) Gecko/20100101 Firefox/120.0"
        )
        db_session.add(search2)
        db_session.commit()
        
        # Both should be saved as they have different fingerprints
        assert search1.id != search2.id
        assert search1.fingerprint_hash != search2.fingerprint_hash
    
    def test_same_browser_different_ips(self, db_session: Session):
        """Test that same browser from different IPs are tracked separately"""
        # First search from home IP
        search1 = JobSearch(
            fingerprint_hash="home_hash_123",
            client_ip="192.168.1.100",
            user_agent="Mozilla/5.0 Test Browser"
        )
        db_session.add(search1)
        db_session.commit()
        
        # Second search from work IP (different IP = different fingerprint)
        search2 = JobSearch(
            fingerprint_hash="work_hash_456",
            client_ip="10.0.0.50",  # Different IP
            user_agent="Mozilla/5.0 Test Browser"  # Same user agent
        )
        db_session.add(search2)
        db_session.commit()
        
        # Both should be saved as they have different fingerprints
        assert search1.id != search2.id
        assert search1.fingerprint_hash != search2.fingerprint_hash 