# JobFinder AI - AI-Powered Job Board Platform

A comprehensive job board application that combines AI-powered job matching, ghost job detection, and subscription-based premium features for both job seekers and employers.

## 🚀 Features

### For Job Seekers
- **Freemium Model**: Browse jobs for free (company names hidden), premium access for full details
- **AI-Powered Job Matching**: Intelligent job recommendations based on skills and experience
- **Smart Notifications**: Get notified when matching jobs become available
- **AI Resume Optimization**: AI-powered resume and cover letter optimization
- **Data Privacy Protection**: Ensures your data is not accessible to big companies

### For Employers
- **Job Posting Platform**: Post and manage job listings with advanced features
- **AI Job Validation**: Detect and prevent ghost job postings
- **Premium Plans**: Starter, Professional, and Enterprise tiers
- **Analytics Dashboard**: Track job posting performance and applicant metrics

### Technical Features
- **Ghost Job Detection**: Advanced algorithms to identify fake job postings
- **Device Fingerprinting**: Prevents abuse of free trial features
- **Real-time Notifications**: Email and in-app notifications
- **Responsive Design**: Mobile-first, modern UI/UX

## 📁 Project Structure

```
ghost_proof_ai/
├── backend/                 # FastAPI backend
│   ├── database/           # Database models and configuration
│   ├── services/           # Business logic services
│   ├── tests/              # Unit and integration tests
│   ├── main.py             # FastAPI application entry point
│   └── requirements.txt    # Python dependencies
├── frontend/               # React.js frontend
│   ├── src/                # Source code
│   ├── public/             # Static assets
│   ├── package.json        # Node.js dependencies
│   └── tailwind.config.js  # Tailwind CSS configuration
├── .github/                # GitHub Actions CI/CD workflows
└── README.md               # This file
```

## 🛠️ Prerequisites

- **Python 3.9+** with pip
- **Node.js 18+** with npm
- **PostgreSQL** (for production) or SQLite (for development)
- **Git**

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd ghost_proof_ai
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your configuration

# Run the backend server
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Set up environment variables
cp .env.example .env
# Edit .env with your configuration

# Start development server
npm start
```

### 4. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 🔧 Environment Variables

### Backend (.env)

```bash
# Database
DATABASE_URL=sqlite:///./ghost_proof_ai.db

# OpenAI
OPENAI_API_KEY=your_openai_api_key

# Stripe
STRIPE_SECRET_KEY=your_stripe_secret_key
STRIPE_PUBLISHABLE_KEY=your_stripe_publishable_key

# Email (SMTP)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
FROM_EMAIL=noreply@jobfinderai.com

# Security
SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### Frontend (.env)

```bash
REACT_APP_API_URL=http://localhost:8000
REACT_APP_STRIPE_PUBLISHABLE_KEY=your_stripe_publishable_key
```

## 🧪 Testing

### Backend Tests

```bash
cd backend

# Install test dependencies
pip install -r tests/requirements-test.txt

# Run all tests
python tests/run_all_tests.py

# Run specific test categories
pytest tests/ -m unit
pytest tests/ -m integration
pytest tests/ -m api
```

### Frontend Tests

```bash
cd frontend

# Run tests
npm test

# Run tests with coverage
npm run test:coverage

# Run linting
npm run lint
```

## 🚀 Deployment

### Backend Deployment

1. **Set up production database** (PostgreSQL recommended)
2. **Configure environment variables** for production
3. **Set up reverse proxy** (Nginx/Apache)
4. **Use production WSGI server** (Gunicorn + Uvicorn)

```bash
# Install production dependencies
pip install gunicorn

# Run with Gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Frontend Deployment

1. **Build production bundle**
```bash
npm run build
```

2. **Deploy build folder** to your web server or CDN

## 🔒 Security Features

- **JWT Authentication**: Secure token-based authentication
- **Password Hashing**: Bcrypt password encryption
- **Device Fingerprinting**: Prevents trial abuse
- **Input Validation**: Comprehensive input sanitization
- **Rate Limiting**: API rate limiting to prevent abuse

## 📊 Monitoring & Analytics

- **GitHub Actions CI/CD**: Automated testing and deployment
- **Test Coverage**: Maintain 80%+ code coverage
- **Code Quality**: Automated linting and formatting
- **Security Audits**: Automated security vulnerability scanning

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- **Code Style**: Follow PEP 8 (Python) and ESLint (JavaScript)
- **Testing**: Write tests for new features
- **Documentation**: Update documentation for API changes
- **Commits**: Use conventional commit messages

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Issues**: Report bugs and feature requests via GitHub Issues
- **Documentation**: Check the [Wiki](wiki-link) for detailed guides
- **Community**: Join our [Discord](discord-link) for discussions

## 🔄 Changelog

### v1.0.0 (Current)
- Initial release with core job board functionality
- AI-powered job matching and validation
- Subscription-based premium features
- Ghost job detection system
- Comprehensive testing framework
- CI/CD pipeline with GitHub Actions

## 🙏 Acknowledgments

- **OpenAI** for AI-powered features
- **Stripe** for payment processing
- **FastAPI** for the robust backend framework
- **React** for the modern frontend framework
- **Tailwind CSS** for the beautiful UI components

---

**Note**: This project uses a freemium model where job seekers can browse jobs for free (with hidden company names) and upgrade to premium for full access. The system includes robust abuse prevention through device fingerprinting and trial management. 