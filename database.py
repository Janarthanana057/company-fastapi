from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker,declarative_base
#DATABASE_URL = "sqlite:///./employee.db"
import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:Jana123@localhost:5432/employee_db"
)
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()