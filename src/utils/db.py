# Configure the database connection

from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import create_engine
from src.utils.settings import settings

Base = declarative_base()

db_url=settings.DATABASE_URL

engine = create_engine(url=db_url)
#create_engine helps to connect to database providing all the information of db connection

session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
#creates and object for a session, everytime we connect to the database known as session

def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()