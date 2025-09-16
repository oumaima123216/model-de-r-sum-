
from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.orm import declarative_base, sessionmaker

db_url = "sqlite:///resume.db"
engine= create_engine(db_url)
Base= declarative_base()
class document_QHSE(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True, autoincrement=True)
    titre = Column(String(255))
    texte_original = Column(Text)
    
    resume_court = Column(Text) 
   
    resume_moyen = Column(Text)
   
    resume_long = Column(Text)

Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()

