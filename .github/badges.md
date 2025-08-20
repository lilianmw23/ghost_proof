# GitHub Actions Badges

Add these badges to your main README.md to show CI/CD status:

## 🧪 Test Status

```markdown
[![Backend Tests](https://github.com/{username}/{repo}/workflows/Backend%20CI/badge.svg)](https://github.com/{username}/{repo}/actions?query=workflow%3A%22Backend+CI%22)
[![Test Coverage](https://codecov.io/gh/{username}/{repo}/branch/main/graph/badge.svg)](https://codecov.io/gh/{username}/{repo})
[![Code Quality](https://github.com/{username}/{repo}/workflows/Backend%20Tests/badge.svg)](https://github.com/{username}/{repo}/actions?query=workflow%3A%22Backend+Tests%22)
```

## 🔒 Security & Quality

```markdown
[![Security Audit](https://github.com/{username}/{repo}/workflows/Backend%20CI/badge.svg?branch=main)](https://github.com/{username}/{repo}/actions?query=workflow%3A%22Backend+CI%22)
[![Code Style](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Python Version](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/downloads/)
```

## 📊 Example README Section

```markdown
## 🚀 Status

[![Backend Tests](https://github.com/{username}/{repo}/workflows/Backend%20CI/badge.svg)](https://github.com/{username}/{repo}/actions?query=workflow%3A%22Backend+CI%22)
[![Test Coverage](https://codecov.io/gh/{username}/{repo}/branch/main/graph/badge.svg)](https://codecov.io/gh/{username}/{repo})
[![Code Quality](https://github.com/{username}/{repo}/workflows/Backend%20Tests/badge.svg)](https://github.com/{username}/{repo}/actions?query=workflow%3A%22Backend+Tests%22)

- ✅ **Tests**: All backend tests passing
- 📊 **Coverage**: 80%+ test coverage maintained
- 🔒 **Security**: Regular security audits
- 🎯 **Quality**: Automated code quality checks
```

## 🔧 Setup Instructions

1. **Replace placeholders**:
   - `{username}` → Your GitHub username
   - `{repo}` → Your repository name

2. **Add to README.md**:
   - Place badges at the top of your README
   - Update status descriptions regularly

3. **Customize colors**:
   - Badges automatically show status
   - Green = passing, red = failing, yellow = in progress

## 📈 Badge Benefits

- **Visual Status**: Quick overview of project health
- **Team Confidence**: Shows code quality to contributors
- **User Trust**: Demonstrates active maintenance
- **Professional Look**: Industry standard practice 