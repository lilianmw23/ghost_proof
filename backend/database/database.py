try:
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.ext.declarative import declarative_base
    import os
    import sqlite3
    
    # Use SQLite for development (no setup required)
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DB_PATH = os.path.join(BASE_DIR, "ghost_proof_ai.db")
    DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DB_PATH}")
    
    # Create engine
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False, "timeout": 30} if "sqlite" in DATABASE_URL else {},
        pool_pre_ping=True,
    )
    
    # Create SessionLocal class
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    # Create Base class
    Base = declarative_base()
    
    # Dependency to get database session
    def get_db():
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()
    
    # Create all tables
    def create_tables():
        try:
            # Import models here to avoid circular imports
            import sys
            import os
            current_dir = os.path.dirname(os.path.abspath(__file__))
            parent_dir = os.path.dirname(current_dir)
            if parent_dir not in sys.path:
                sys.path.insert(0, parent_dir)
            
            from database.models import Base, User, JobValidation, Application, Payment, Employer, JobPosting, JobApplication, PricingPlan, EmployerSubscription, JobVerification, SavedJob, JobRepostHistory, SubscriptionTier, CandidateVetting
            Base.metadata.create_all(bind=engine)
            
            # Lightweight migrations for SQLite
            if DATABASE_URL.startswith("sqlite"):
                try:
                    # Use raw sqlite3 to run PRAGMA checks
                    db_path = DB_PATH
                    conn = sqlite3.connect(db_path)
                    cur = conn.cursor()
                    
                    # Ensure users table exists
                    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
                    if cur.fetchone() is None:
                        # Create via SQLAlchemy metadata
                        Base.metadata.create_all(bind=engine)
                    else:
                        cur.execute("PRAGMA table_info(users)")
                        user_cols = {row[1] for row in cur.fetchall()}
                        for col, col_type in {"password_reset_token": "TEXT", "password_reset_expires_at": "DATETIME"}.items():
                            if col not in user_cols:
                                try:
                                    cur.execute(f"ALTER TABLE users ADD COLUMN {col} {col_type}")
                                except Exception as e:
                                    print(f"Migration note: could not add users.{col}: {e}")
                    
                    # Ensure job_validations table and columns exist
                    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='job_validations'")
                    if cur.fetchone() is None:
                        Base.metadata.create_all(bind=engine)
                    else:
                        cur.execute("PRAGMA table_info(job_validations)")
                        existing_cols = {row[1] for row in cur.fetchall()}
                        # Columns we rely on in endpoints/UI
                        wanted_cols = {
                            "location": "TEXT",
                            "career_page_url": "TEXT",
                            "validation_data": "TEXT",
                            "custom_ai_prediction": "TEXT"
                        }
                        for col, col_type in wanted_cols.items():
                            if col not in existing_cols:
                                try:
                                    cur.execute(f"ALTER TABLE job_validations ADD COLUMN {col} {col_type}")
                                except Exception as e:
                                    # Ignore if another process added it in the meantime
                                    print(f"Migration note: could not add column {col}: {e}")
                    conn.commit()
                    conn.close()
                except Exception as e:
                    print(f"SQLite migration check failed: {e}")
            
            print("Database tables created successfully")
        except Exception as e:
            print(f"Database initialization error: {e}")
            # Continue without database for now

except ImportError as e:
    print(f"SQLAlchemy not available: {e}")
    # Mock classes if SQLAlchemy is not available
    class Base:
        pass
    
    def get_db():
        yield None
    
    def create_tables():
        print("Database not available - using mock mode") 