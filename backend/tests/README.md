# GhostProof AI Backend Tests

This directory contains comprehensive unit tests for the GhostProof AI backend application. These tests ensure code quality, prevent regressions, and must be run before implementing any new features.

## 🧪 Test Structure

```
tests/
├── conftest.py              # Pytest configuration and fixtures
├── test_api_endpoints.py    # API endpoint tests
├── test_models.py           # Database model tests
├── test_services.py         # Service layer tests
├── test_fingerprinting.py   # Fingerprinting and trial management tests
├── pytest.ini              # Pytest configuration
├── requirements-test.txt    # Test dependencies
└── run_all_tests.py        # Test runner script
```

## 🚀 Quick Start

### 1. Install Test Dependencies

```bash
cd backend
pip install -r tests/requirements-test.txt
```

### 2. Run All Tests

```bash
# From the backend directory
python tests/run_all_tests.py

# Or directly with pytest
pytest tests/ -v --cov=. --cov-report=html
```

### 3. Run Specific Test Files

```bash
# Run specific test file
python tests/run_all_tests.py test_api_endpoints.py

# Or with pytest
pytest tests/test_api_endpoints.py -v
```

## 📋 Test Categories

### API Endpoint Tests (`test_api_endpoints.py`)
- **Job Seeker Registration**: Tests user registration, validation, and error handling
- **Trial Status Checking**: Tests the fingerprinting system for free trial management
- **Authentication**: Tests login endpoints and credential validation
- **Job Validation**: Tests job posting validation endpoints
- **Error Handling**: Tests proper HTTP status codes and error responses

### Database Model Tests (`test_models.py`)
- **User Models**: Tests User, JobSeeker, and Employer models
- **Job Models**: Tests JobPosting, JobApplication, and SavedJob models
- **Subscription Models**: Tests SubscriptionTier and EmployerSubscription
- **Fingerprinting**: Tests JobSearch model for trial tracking
- **Relationships**: Tests model relationships and foreign key constraints

### Service Tests (`test_services.py`)
- **AI Job Matcher**: Tests AI-powered job matching algorithms
- **Email Notifications**: Tests email service functionality
- **Job Validator**: Tests job validation and ghost job detection
- **Fallback Mechanisms**: Tests service behavior when external APIs are unavailable

### Fingerprinting Tests (`test_fingerprinting.py`)
- **Fingerprint Generation**: Tests consistent hash generation
- **Trial Management**: Tests free trial limit enforcement
- **Bypass Prevention**: Tests prevention of fingerprinting bypass attempts
- **Database Tracking**: Tests proper storage and retrieval of search records

## 🎯 Test Coverage Requirements

- **Minimum Coverage**: 80%
- **Critical Paths**: 100% coverage required
- **New Features**: Must have tests before implementation
- **Bug Fixes**: Must include regression tests

## 🔧 Test Configuration

### Pytest Configuration (`pytest.ini`)
- Verbose output with short tracebacks
- Coverage reporting with HTML output
- Custom markers for test categorization
- Warning suppression for cleaner output

### Test Fixtures (`conftest.py`)
- **Database Sessions**: Fresh database for each test
- **Mock Services**: OpenAI, Stripe, SMTP mocking
- **Sample Data**: Predefined test data structures
- **FastAPI Client**: Test client for API endpoint testing

## 📊 Running Tests with Coverage

```bash
# Run with coverage report
pytest tests/ --cov=. --cov-report=term-missing --cov-report=html

# Generate coverage report
coverage run -m pytest tests/
coverage report
coverage html  # Opens in browser
```

## 🚨 Pre-Implementation Testing

**Before implementing any new feature, you MUST:**

1. **Run existing tests** to ensure no regressions
2. **Write tests** for the new functionality
3. **Achieve 80%+ coverage** for new code
4. **Pass all tests** before committing

### Example Workflow

```bash
# 1. Run existing tests
python tests/run_all_tests.py

# 2. Write tests for new feature
# Edit test file or create new one

# 3. Run tests again
python tests/run_all_tests.py

# 4. Implement feature
# Edit source code

# 5. Run tests to ensure everything works
python tests/run_all_tests.py

# 6. Commit only after all tests pass
git add .
git commit -m "Add new feature with tests"
```

## 🐛 Debugging Tests

### Common Issues

1. **Import Errors**: Ensure you're in the backend directory
2. **Database Errors**: Check that test database is properly configured
3. **Mock Issues**: Verify mock objects are properly configured

### Debug Mode

```bash
# Run with debug output
pytest tests/ -v -s --tb=long

# Run single test with debug
pytest tests/test_api_endpoints.py::TestJobSeekerRegistration::test_successful_registration -v -s
```

## 📈 Test Metrics

- **Total Tests**: 50+ test cases
- **Coverage Target**: 80% minimum
- **Critical Paths**: 100% coverage
- **Performance**: Tests should complete in <30 seconds

## 🔒 Security Testing

Tests include security-related validations:
- **Input Validation**: Tests for SQL injection prevention
- **Authentication**: Tests for proper access control
- **Data Sanitization**: Tests for XSS prevention
- **Rate Limiting**: Tests for abuse prevention

## 📝 Adding New Tests

### Test File Structure

```python
"""
Unit tests for [Feature Name]
"""
import pytest
from unittest.mock import Mock, patch

class TestFeatureName:
    """Test [Feature Name] functionality"""
    
    def test_feature_basic_functionality(self):
        """Test basic feature functionality"""
        # Arrange
        # Act
        # Assert
        pass
    
    @pytest.mark.asyncio
    async def test_feature_async_functionality(self):
        """Test async feature functionality"""
        # Arrange
        # Act
        # Assert
        pass
```

### Test Naming Conventions

- **Test Classes**: `TestFeatureName` (PascalCase)
- **Test Methods**: `test_feature_behavior` (snake_case)
- **Descriptive Names**: Clear indication of what is being tested

## 🎉 Success Criteria

Tests are considered successful when:
- ✅ All tests pass
- ✅ Coverage ≥ 80%
- ✅ No critical warnings
- ✅ Performance within acceptable limits
- ✅ Security tests pass

## 📞 Support

If you encounter issues with tests:
1. Check the test output for specific error messages
2. Verify all dependencies are installed
3. Ensure you're in the correct directory
4. Check that the backend server is not running (port conflicts)

---

**Remember: Tests are your safety net. Run them early, run them often! 🧪✨**
