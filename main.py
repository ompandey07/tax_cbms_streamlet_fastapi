# main.py - Updated FastAPI backend with refined sync reason for success
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import requests
from models import BillCreate, Bill
from database import get_db, BillDB
from pydantic import ValidationError
from datetime import datetime

app = FastAPI()

# Test credentials from the official documentation sample
USERNAME = "Test_CBMS"  # Updated to match sample
PASSWORD = "test@321"   # Updated to match sample
# For live, replace with actual Taxpayer Portal credentials
# USERNAME = "your_live_user_id"
# PASSWORD = "your_live_password"

CBMS_API_URL = "https://cbapi.ird.gov.np/api/bill"

@app.post("/bills/", response_model=Bill)
def create_bill(bill: BillCreate, db: Session = Depends(get_db)):
    db_bill = BillDB(**bill.dict())
    db.add(db_bill)
    db.commit()
    db.refresh(db_bill)
    return Bill.from_orm(db_bill)

@app.get("/bills/", response_model=list[Bill])
def read_bills(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    bills = db.query(BillDB).offset(skip).limit(limit).all()
    return bills

@app.get("/bills/{bill_id}", response_model=Bill)
def read_bill(bill_id: int, db: Session = Depends(get_db)):
    bill = db.query(BillDB).filter(BillDB.id == bill_id).first()
    if bill is None:
        raise HTTPException(status_code=404, detail="Bill not found")
    return bill

@app.post("/sync_bill/{bill_id}", response_model=Bill)
def sync_bill(bill_id: int, db: Session = Depends(get_db)):
    bill = db.query(BillDB).filter(BillDB.id == bill_id).first()
    if bill is None:
        raise HTTPException(status_code=404, detail="Bill not found")
    
    if bill.synced_with_ird:
        raise HTTPException(status_code=400, detail="Bill already synced")

    # Prepare payload with all required fields based on new data
    current_bs_date = "2082.06.15"  # BS date for Sep 15, 2025 (Ashoj 2082)
    payload = {
        "username": USERNAME,
        "password": PASSWORD,
        "seller_pan": bill.seller_pan,
        "buyer_pan": bill.buyer_pan,
        "fiscal_year": bill.fiscal_year,  # e.g., "2082.083" or adjust to "82.06"
        "buyer_name": bill.buyer_name if bill.buyer_name else "",
        "invoice_number": bill.invoice_number,
        "invoice_date": current_bs_date,  # Using current BS date
        "total_sales": float(bill.total_sales) if bill.total_sales else 0.0,
        "taxable_sales_vat": float(bill.taxable_sales_vat) if bill.taxable_sales_vat else 0.0,
        "vat": float(bill.vat) if bill.vat else 0.0,
        "excisable_amount": float(bill.excisable_amount) if bill.excisable_amount else 0.0,
        "excise": float(bill.excise) if bill.excise else 0.0,
        "taxable_sales_hst": float(bill.taxable_sales_hst) if bill.taxable_sales_hst else 0.0,
        "hst": float(bill.hst) if bill.hst else 0.0,
        "amount_for_esf": float(bill.amount_for_esf) if bill.amount_for_esf else 0.0,
        "esf": float(bill.esf) if bill.esf else 0.0,
        "export_sales": float(bill.export_sales) if bill.export_sales else 0.0,
        "tax_exempted_sales": float(bill.tax_exempted_sales) if bill.tax_exempted_sales else 0.0,
        "isrealtime": True,
        "datetimeclient": datetime.now().strftime("%Y-%m-%dT%H:%M:%S")  # ISO format
    }

    # Validate payload against BillCreate model
    try:
        BillCreate(**payload)
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=f"Invalid bill data: {e.errors()}")

    try:
        response = requests.post(CBMS_API_URL, json=payload, headers={"Content-Type": "application/json"})
        response_data = response.json() if response.text and response.headers.get('Content-Type') == 'application/json' else {"message": str(response.status_code)}
        response_code = response_data.get("message", str(response.status_code))

        # Log the reason based on API response codes
        reason = "Unknown error"
        if response.status_code == 200 and response_code == "200":
            reason = "Sync successful"
        elif response.status_code == 400 and response_code == "104":
            reason = "Model invalid - Check for missing fields, incorrect format (e.g., invoice_date must be YYYY.MM.DD in BS), or invalid data."
        elif response.status_code == 400 and response_code == "100":
            reason = "API credentials do not match - Verify username and password."
        elif response.status_code == 400 and response_code == "102":
            reason = "Exception while saving bill details - Check model fields and values."
        elif response.status_code == 400 and response_code == "101":
            reason = "Bill already exists - Use a different invoice number."
        elif response.status_code == 500 or response_code == "103":
            reason = "Unknown exception - Check API URL and model fields/values."
        elif response.status_code != 200:
            reason = f"HTTP Error {response.status_code} - Check connectivity or API server status."

        bill.sync_response = f"Status: {response.status_code}, Response: {response_code}, Reason: {reason}"
        
        if response.status_code == 200 and response_code == "200":
            bill.synced_with_ird = True
        else:
            bill.synced_with_ird = False
        
        db.commit()
        db.refresh(bill)
        return bill
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=500, detail=f"Connection error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))