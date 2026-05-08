from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os

db_url = os.getenv("DATABASE_URL")
engine = create_engine(
    db_url,
    pool_pre_ping=True
)
session = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)