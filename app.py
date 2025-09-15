import streamlit as st
import requests
import pandas as pd
from models import BillCreate
from datetime import date

BACKEND_URL = "http://localhost:8000"

st.title("CBMS Bill Sync App")

# Form to add new bill with grid layout using columns
st.header("Add New Bill")
with st.form("Add Bill"):
    col1, col2, col3 = st.columns(3)

    with col1:
        seller_pan = st.text_input("Seller PAN", value="999999999")
        buyer_pan = st.text_input("Buyer PAN", value="123456789")
        fiscal_year = st.text_input("Fiscal Year", value="2082.083")
        buyer_name = st.text_input("Buyer Name", value="")
        invoice_number = st.text_input("Invoice Number", value="102")
        invoice_date = st.text_input("Invoice Date (e.g., 2082.06.15)")

    with col2:
        total_sales = st.number_input("Total Sales", value=1130.0)
        taxable_sales_vat = st.number_input("Taxable Sales VAT", value=1000.0)
        vat = st.number_input("VAT", value=130.0)
        excisable_amount = st.number_input("Excisable Amount", value=0.0)
        excise = st.number_input("Excise", value=0.0)

    with col3:
        taxable_sales_hst = st.number_input("Taxable Sales HST", value=0.0)
        hst = st.number_input("HST", value=0.0)
        amount_for_esf = st.number_input("Amount for ESF", value=0.0)
        esf = st.number_input("ESF", value=0.0)
        export_sales = st.number_input("Export Sales", value=0.0)
        tax_exempted_sales = st.number_input("Tax Exempted Sales", value=0.0)
    
    submitted = st.form_submit_button("Submit")
    if submitted:
        bill_data = BillCreate(
            seller_pan=seller_pan,
            buyer_pan=buyer_pan,
            fiscal_year=fiscal_year,
            buyer_name=buyer_name,
            invoice_number=invoice_number,
            invoice_date=invoice_date,
            total_sales=total_sales,
            taxable_sales_vat=taxable_sales_vat,
            vat=vat,
            excisable_amount=excisable_amount,
            excise=excise,
            taxable_sales_hst=taxable_sales_hst,
            hst=hst,
            amount_for_esf=amount_for_esf,
            esf=esf,
            export_sales=export_sales,
            tax_exempted_sales=tax_exempted_sales
        )
        response = requests.post(f"{BACKEND_URL}/bills/", json=bill_data.model_dump())
        if response.status_code == 200:
            st.success("Bill added successfully!")
        else:
            st.error(f"Error adding bill: {response.text}")

# Bills list with only selected fields
st.header("Bills List")
response = requests.get(f"{BACKEND_URL}/bills/")
if response.status_code == 200:
    bills = response.json()
    if bills:
        # Keep only the requested fields
        df_data = []
        for bill in bills:
            df_data.append({
                "ID": bill['id'],
                "Invoice Number": bill['invoice_number'],
                "Buyer Name": bill['buyer_name'],
                "Invoice Date": bill['invoice_date'],
                "Synced with IRD": "Yes" if bill['synced_with_ird'] else "No",
                "Sync Response": bill.get('sync_response', 'N/A')
            })
        df = pd.DataFrame(df_data)
        # Display with full container width and no index
        st.dataframe(df, hide_index=True, use_container_width=True)

        # Sync buttons - selectbox for sync
        st.subheader("Sync a Bill")
        bill_ids = [bill['id'] for bill in bills if not bill['synced_with_ird']]
        if bill_ids:
            selected_id = st.selectbox("Select Bill ID to Sync", bill_ids)
            if st.button("Sync Selected Bill"):
                sync_response = requests.post(f"{BACKEND_URL}/sync_bill/{selected_id}")
                if sync_response.status_code == 200:
                    st.success("Sync attempted! Refresh to see status.")
                else:
                    st.error(f"Error syncing bill: {sync_response.text}")
        else:
            st.info("All bills are synced or no bills available.")
    else:
        st.info("No bills found.")
else:
    st.error(f"Error fetching bills: {response.text}")
