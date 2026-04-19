from sqlalchemy import create_engine
from env import Secrets
from sqlalchemy.orm import sessionmaker

secrets = Secrets()

engine = create_engine(secrets.POSTGRES_DB_URI)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
