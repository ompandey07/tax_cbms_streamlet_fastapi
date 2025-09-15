# database.py - SQLite setup with SQLAlchemy
from sqlalchemy import create_engine, Column, Integer, String, Boolean, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime

SQLALCHEMY_DATABASE_URL = "sqlite:///./bills.db"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class BillDB(Base):
    __tablename__ = "bills"

    id = Column(Integer, primary_key=True, index=True)
    seller_pan = Column(String, index=True)
    buyer_pan = Column(String)
    fiscal_year = Column(String)
    buyer_name = Column(String)
    invoice_number = Column(String, index=True)
    invoice_date = Column(String)
    total_sales = Column(Float)
    taxable_sales_vat = Column(Float)
    vat = Column(Float)
    excisable_amount = Column(Float)
    excise = Column(Float)
    taxable_sales_hst = Column(Float)
    hst = Column(Float)
    amount_for_esf = Column(Float)
    esf = Column(Float)
    export_sales = Column(Float)
    tax_exempted_sales = Column(Float)
    synced_with_ird = Column(Boolean, default=False)
    sync_response = Column(String, nullable=True)
    datetime_client = Column(DateTime, default=datetime.datetime.now)

# Create the database tables
Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()