# GitHub Actions CI/CD Pipeline

This directory contains GitHub Actions workflows that automatically run tests and quality checks on every push and pull request.

## 🚀 Quick Setup

### 1. Enable GitHub Actions

1. Go to your repository on GitHub
2. Click on the **Actions** tab
3. Click **Enable Actions** if not already enabled

### 2. Branch Protection Rules

Set up branch protection to enforce test requirements:

1. Go to **Settings** → **Branches**
2. Click **Add rule** for `main` and `develop` branches
3. Enable these options:
   - ✅ **Require a pull request before merging**
   - ✅ **Require status checks to pass before merging**
   - ✅ **Require branches to be up to date before merging**
   - ✅ **Include administrators**
4. In **Status checks that are required**, add:
   - `Backend Tests & Quality Checks`
   - `Backend CI`

### 3. Required Status Checks

The following checks must pass before merging:

- ✅ **Backend Tests & Quality Checks** - Unit tests, coverage, quality
- ✅ **Backend CI** - Integration tests, security audit
- ✅ **Test Coverage ≥ 80%** - Code coverage requirement
- ✅ **Code Quality** - Formatting, style, complexity
- ✅ **Security Audit** - Vulnerability scanning

## 📋 Workflow Files

### `backend-ci.yml` (Main Workflow)
- **Triggers**: Every push to any branch, PR to main/develop
- **Runs**: Backend tests, coverage, quality checks
- **Database**: PostgreSQL test database
- **Coverage**: Minimum 80% required

### `backend-tests.yml` (Comprehensive Testing)
- **Triggers**: Push/PR to main/develop with backend changes
- **Runs**: Multi-Python version testing, frontend tests, integration tests
- **Performance**: Basic performance validation
- **Notifications**: Success/failure reporting

## 🔧 Local Testing

Before pushing, run tests locally:

```bash
# Backend tests
cd backend
python tests/run_all_tests.py

# Or with pytest directly
pytest tests/ -v --cov=. --cov-fail-under=80

# Code quality checks
black .                    # Format code
flake8 .                   # Style check
pip install safety && safety check  # Security audit
```

## 📊 Coverage Requirements

- **Minimum Coverage**: 80%
- **Critical Paths**: 100% coverage required
- **New Features**: Must have tests before implementation
- **Bug Fixes**: Must include regression tests

## 🚨 Failure Handling

### If Tests Fail:
1. **Check the logs** in the Actions tab
2. **Fix the failing tests** locally
3. **Run tests again** to ensure they pass
4. **Push the fixes** to trigger new CI run

### Common Issues:
- **Coverage below 80%**: Add more tests
- **Code quality issues**: Run `black .` and fix style issues
- **Security vulnerabilities**: Update dependencies or fix code
- **Database connection**: Check PostgreSQL service health

## 🔄 Workflow Lifecycle

```
Push/PR → Trigger CI → Run Tests → Quality Checks → Security Audit → Report Results
   ↓
Success: ✅ Ready to merge
Failure: ❌ Fix issues and retry
```

## 📈 Benefits

- **Automated Testing**: No manual test running required
- **Quality Gate**: Prevents bad code from merging
- **Early Detection**: Catches issues before they reach production
- **Team Collaboration**: Everyone knows the code quality status
- **Deployment Safety**: Only tested code gets deployed

## 🛠️ Customization

### Environment Variables
- `DATABASE_URL`: Test database connection
- `SECRET_KEY`: Test secret key
- `OPENAI_API_KEY`: Dummy key for testing

### Test Configuration
- Modify `backend/tests/pytest.ini` for test settings
- Update `backend/tests/conftest.py` for fixtures
- Adjust coverage thresholds in workflows

### Adding New Checks
1. Create new workflow file in `.github/workflows/`
2. Add required status check to branch protection
3. Update this README with new requirements

## 📞 Support

If you encounter issues:

1. **Check Actions logs** for specific error messages
2. **Verify local tests pass** before pushing
3. **Check branch protection** settings
4. **Review workflow syntax** for errors
5. **Contact team** if issues persist

---

**Remember: CI/CD is your safety net. Keep it green! 🟢✨** 