import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    MODEL_NAME = "gemini-2.5-flash"
    
    INCIDENT_TEMPLATES = {
        "malware": "Malware Incident Report",
        "phishing": "Phishing Attack Report", 
        "ddos": "DDoS Attack Report",
        "unauthorized_access": "Unauthorized Access Report",
        "data_breach": "Data Breach Report"
    }
    
    COMPLIANCE_STANDARDS = ["NIST", "ISO27001", "GDPR", "HIPAA", "PCI-DSS"]

settings = Settings()