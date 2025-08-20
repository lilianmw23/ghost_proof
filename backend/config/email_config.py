import os

# Load environment variables if python-dotenv is available
try:
    from dotenv import load_dotenv
    load_dotenv("../../.env")
except ImportError:
    pass

# Email Configuration
EMAIL_CONFIG = {
    "smtp_server": os.getenv("SMTP_SERVER", "smtp.gmail.com"),
    "smtp_port": int(os.getenv("SMTP_PORT", "587")),
    "smtp_username": os.getenv("SMTP_USERNAME"),
    "smtp_password": os.getenv("SMTP_PASSWORD"),
    "from_email": os.getenv("FROM_EMAIL", "noreply@jobfinderai.com"),
    "from_name": os.getenv("FROM_NAME", "JobFinder AI"),
    
    # Email Templates
    "templates": {
        "job_notification": {
            "subject": "🎯 New Job Match: {job_title} at {company}",
            "template_file": "job_notification.html"
        },
        "daily_digest": {
            "subject": "📧 Your Daily Job Digest - {count} New Opportunities",
            "template_file": "daily_digest.html"
        },
        "welcome": {
            "subject": "🎉 Welcome to JobFinder AI Premium!",
            "template_file": "welcome.html"
        }
    }
}

# Email Settings
EMAIL_SETTINGS = {
    "max_notifications_per_day": 5,  # Maximum notifications per job seeker per day
    "match_score_threshold": 60,      # Minimum match score to send notification
    "digest_send_time": "09:00",      # Time to send daily digest (24-hour format)
    "notification_cooldown": 3600,    # Seconds between notifications for the same job seeker
}

# Notification Preferences
NOTIFICATION_PREFERENCES = {
    "immediate": {
        "enabled": True,
        "match_score_threshold": 80,
        "max_per_day": 3
    },
    "daily_digest": {
        "enabled": True,
        "match_score_threshold": 50,
        "max_per_day": 10
    },
    "weekly_summary": {
        "enabled": True,
        "match_score_threshold": 40,
        "max_per_day": 20
    }
} 