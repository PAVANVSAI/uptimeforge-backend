from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker,DeclarativeBase
from app.core.config import DB_HOST,DB_NAME,DB_PASSWORD,DB_PORT,DB_USER

DATABASE_URL =f"postgresql+psycopg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine=create_engine(DATABASE_URL,connect_args={
    "sslmode": "require",
    "options": "-csearch_path=utf"
})
SessionLocal=sessionmaker(autoflush=False,autocommit=False,bind=engine)
class Base(DeclarativeBase):
    pass
def get():
    db=SessionLocal()
    try :
        yield db
    finally:
        db.close()