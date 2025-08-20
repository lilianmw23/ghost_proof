#!/usr/bin/env python3
"""
Script to seed the database with initial pricing plans for employers
"""

import sys
import os
from datetime import datetime, timedelta

# Add the current directory to the path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.database import SessionLocal
from database.models import PricingPlan

def seed_pricing_plans():
    db = SessionLocal()
    if not db:
        print("Failed to get database session")
        return
    
    try:
        # Check if plans already exist
        existing_plans = db.query(PricingPlan).all()
        if existing_plans:
            print("Pricing plans already exist, updating prices...")
            # Update existing plans with new competitive pricing
            for plan in existing_plans:
                if plan.name == "Basic":
                    plan.price = 29.0
                    plan.job_posts_limit = 5
                    plan.features = "5 active job postings, Basic analytics, Email support, 30-day job listings"
                elif plan.name == "Professional":
                    plan.price = 79.0
                    plan.job_posts_limit = 25
                    plan.featured_jobs_limit = 3
                    plan.features = "25 active job postings, 3 featured jobs, Advanced analytics, Priority support, Company branding, 60-day job listings"
                elif plan.name == "Enterprise":
                    plan.price = 199.0
                    plan.job_posts_limit = 100
                    plan.featured_jobs_limit = 10
                    plan.features = "100 active job postings, 10 featured jobs, Premium analytics, Dedicated support, Custom integrations, Advanced reporting, 90-day job listings"
            
            # Check if free tier exists, if not add it
            free_plan = db.query(PricingPlan).filter(PricingPlan.name == "Free").first()
            if not free_plan:
                free_plan = PricingPlan(
                    name="Free",
                    price=0.0,
                    currency="USD",
                    job_posts_limit=1,
                    featured_jobs_limit=0,
                    duration_days=14,
                    features="1 active job posting, Basic listing, 14-day duration, Community support",
                    is_active=True
                )
                db.add(free_plan)
                print("Added free tier plan")
            
            db.commit()
            print("Successfully updated pricing plans with competitive rates")
            return
        
        # Create new competitive pricing plans
        plans = [
            {
                "name": "Free",
                "price": 0.0,
                "currency": "USD",
                "job_posts_limit": 1,
                "featured_jobs_limit": 0,
                "duration_days": 14,
                "features": "1 active job posting, Basic listing, 14-day duration, Community support",
                "is_active": True
            },
            {
                "name": "Basic",
                "price": 29.0,
                "currency": "USD",
                "job_posts_limit": 5,
                "featured_jobs_limit": 0,
                "duration_days": 30,
                "features": "5 active job postings, Basic analytics, Email support, 30-day job listings",
                "is_active": True
            },
            {
                "name": "Professional", 
                "price": 79.0,
                "currency": "USD",
                "job_posts_limit": 25,
                "featured_jobs_limit": 3,
                "duration_days": 60,
                "features": "25 active job postings, 3 featured jobs, Advanced analytics, Priority support, Company branding, 60-day job listings",
                "is_active": True
            },
            {
                "name": "Enterprise",
                "price": 199.0,
                "currency": "USD", 
                "job_posts_limit": 100,
                "featured_jobs_limit": 10,
                "duration_days": 90,
                "features": "100 active job postings, 10 featured jobs, Premium analytics, Dedicated support, Custom integrations, Advanced reporting, 90-day job listings",
                "is_active": True
            }
        ]
        
        for plan_data in plans:
            plan = PricingPlan(**plan_data)
            db.add(plan)
        
        db.commit()
        print(f"Successfully seeded {len(plans)} competitive pricing plans")
        
    except Exception as e:
        print(f"Error seeding pricing plans: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_pricing_plans() 