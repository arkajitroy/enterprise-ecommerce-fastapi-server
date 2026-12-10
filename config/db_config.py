from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DB_URL = "postgresql://postgres:admin@localhost:5432/postgres_fastapi"
engine = create_engine(DB_URL, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db_instance():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()