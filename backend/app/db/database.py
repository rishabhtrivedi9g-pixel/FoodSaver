from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
#load the database URL from the environment variable
import os
from dotenv import load_dotenv
load_dotenv()
database_url=os.getenv("DATABASE_URL")
if not database_url:
    raise ValueError("DATABASE_URL environment variable is not set.")
engine=create_engine(database_url,
                     connect_args={"check_same_thread": False} if "sqlite" in database_url else {})
SessionLocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)
Base=declarative_base()

#Dependencies for FASTAPI database session
def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

# print(f"Connecting to database at {database_url}")