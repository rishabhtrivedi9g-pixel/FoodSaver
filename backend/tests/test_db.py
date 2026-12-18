from sqlalchemy import text
from app.db.database import engine
try:
    with engine.connect() as connection:
        result=connection.execute(text("SELECT 1"))
        print("Database connection successful.")
        print(f"Database URL: {result.scalar()}")
except Exception as e:
    print("Database connection failed.")
    print(f"Error: {e}")
