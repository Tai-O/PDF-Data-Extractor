import streamlit as st
import PyPDF2
import re
from io import BytesIO
from typing import Dict, List, Optional


CONFIGURABLE_FIELDS = {
    "customer_name": {
        "patterns": [r"CUSTOMER NAME[\.\s]*(.+?)\.+", r"Customer Name[:\s]*(.+)$"],
        "description": "Full name of the customer"
    },
    "account_number": {
        "patterns": [r"ACCOUNT NUMBER[\.\s]*(.+?)\.+", r"Account Number[:\s]*(.+)$"],
        "description": "Customer's account number"
    },
    "branch_name": {
        "patterns": [r"BRANCH NAME[\.\s]*(.+?)\.+", r"Branch Name[:\s]*(.+)$"],
        "description": "Name of the bank branch"
    },
    "transaction_date": {
        "patterns": [r"TRANSACTION DATE[\.\s]*(.+?)\.+", r"Transaction Date[:\s]*(.+)$"],
        "description": "Date of the transaction"
    },
    "transaction_value": {
        "patterns": [r"TRANSACTION VALUE[\.\s]*(.+?)\.+", r"Transaction Value[:\s]*(.+)$"],
        "description": "Value of the transaction"
    },
    "beneficiary_name": {
        "patterns": [r"BENEFICIARY'S FULL NAME[\.\s]*(.+?)\.+", r"Beneficiary's Name[:\s]*(.+)$"],
        "description": "Name of the beneficiary"
    }
}

class PDFDataExtractor:
    def __init__(self, fields_config: Dict):
        self.fields_config = fields_config
        self.extracted_data = {}
    
    def extract_text_from_pdf(self, pdf_file) -> str:
        try:
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            raise Exception(f"Error reading PDF: {str(e)}")
    
    def extract_data(self, pdf_text: str) -> Dict:
        results = {}
        
        for field, config in self.fields_config.items():
            value = None
            for pattern in config["patterns"]:
                match = re.search(pattern, pdf_text, re.IGNORECASE | re.MULTILINE)
                if match:
                    value = match.group(1).strip()
                    value = re.sub(r'\.+$', '', value).strip()
                    break
            
            results[field] = value or "Not found"
        
        return results


if "extracted_data" not in st.session_state:
    st.session_state.extracted_data = {}

def main():
    st.title("PDF Form Data Extractor")
    st.write("Upload a PDF form to extract structured data")
    
    uploaded_file = st.file_uploader("Choose a PDF file", type="pdf")
    
    if uploaded_file is not None:
        try:
            extractor = PDFDataExtractor(CONFIGURABLE_FIELDS)
            pdf_text = extractor.extract_text_from_pdf(uploaded_file)
            extracted_data = extractor.extract_data(pdf_text)
            st.session_state.extracted_data = extracted_data
            st.success("Data extracted successfully!")
            st.subheader("Extracted Data")
            
            for field, value in extracted_data.items():
                readable_name = " ".join([word.capitalize() for word in field.split("_")])
                st.write(f"**{readable_name}**: {value}")
    
            with st.expander("View raw extracted text"):
                st.text(pdf_text)
                
        except Exception as e:
            st.error(f"Error processing PDF: {str(e)}")
    
    if st.session_state.extracted_data:
        st.subheader("Extraction History")
        st.json(st.session_state.extracted_data)

if __name__ == "__main__":
    main()