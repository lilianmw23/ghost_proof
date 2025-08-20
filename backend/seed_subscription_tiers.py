#!/usr/bin/env python3
"""
Script to seed subscription tiers in the database
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.database import SessionLocal
from database.models import SubscriptionTier
from sqlalchemy.exc import IntegrityError

def seed_subscription_tiers():
    """Seed the subscription tiers table"""
    db = SessionLocal()
    
    try:
        # Check if tiers already exist
        existing_tiers = db.query(SubscriptionTier).all()
        if existing_tiers:
            print("Subscription tiers already exist, skipping...")
            return
        
        # Create Basic tier
        basic_tier = SubscriptionTier(
            name="Basic",
            description="Essential job posting features for small businesses",
            price_per_month=29.99,
            job_posting_limit=5,
            ai_candidate_vetting=False,
            advanced_analytics=False,
            priority_support=False
        )
        
        # Create Premium tier
        premium_tier = SubscriptionTier(
            name="Premium",
            description="Advanced features including AI candidate vetting",
            price_per_month=99.99,
            job_posting_limit=25,
            ai_candidate_vetting=True,
            advanced_analytics=True,
            priority_support=True
        )
        
        # Add to database
        db.add(basic_tier)
        db.add(premium_tier)
        db.commit()
        
        print("✅ Subscription tiers seeded successfully!")
        print(f"   - Basic: ${basic_tier.price_per_month}/month, {basic_tier.job_posting_limit} jobs")
        print(f"   - Premium: ${premium_tier.price_per_month}/month, {premium_tier.job_posting_limit} jobs + AI vetting")
        
    except IntegrityError as e:
        db.rollback()
        print(f"❌ Error seeding subscription tiers: {e}")
    except Exception as e:
        db.rollback()
        print(f"❌ Unexpected error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_subscription_tiers() 