import streamlit as st
import json
import os
from datetime import datetime
from src.langgraph_workflow import IncidentWorkflow
from src.report_generator import PDFReportGenerator
from config.settings import settings

# Page configuration
st.set_page_config(
    page_title="CyberSec AI Reporter",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
def load_css():
    st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    .incident-card {
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #ff4b4b;
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        margin: 1rem 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        transition: transform 0.2s ease;
    }
    .incident-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0, 0, 0, 0.15);
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 10px;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0, 0, 0, 0.2);
    }
    </style>
    """, unsafe_allow_html=True)

class CyberSecApp:
    def __init__(self):
        self.workflow = IncidentWorkflow()
        self.pdf_gen = PDFReportGenerator()
        load_css()
    
    def dashboard_page(self):
        st.markdown('<div class="main-header">🛡️ CyberSec AI Incident Reporter</div>', unsafe_allow_html=True)
        
        # Simple metrics without pandas
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown('<div class="metric-card">Incidents Processed<br><h2>24</h2>12 this week</div>', unsafe_allow_html=True)
        with col2:
            st.markdown('<div class="metric-card">Avg Response Time<br><h2>15 min</h2>-5 min improvement</div>', unsafe_allow_html=True)
        with col3:
            st.markdown('<div class="metric-card">Compliance Rate<br><h2>98%</h2>2% improvement</div>', unsafe_allow_html=True)
        
        # Quick incident creation
        st.subheader("🚨 Quick Incident Report")
        incident_type = st.selectbox("Incident Type", list(settings.INCIDENT_TEMPLATES.keys()))
        
        if st.button("Start New Report", type="primary"):
            st.session_state.current_page = "incident_creator"
            st.session_state.incident_type = incident_type
            st.rerun()
        
        # Recent incidents table (simple)
        st.subheader("📋 Recent Incidents")
        incidents_data = [
            {"Type": "Malware", "Severity": "High", "Date": "2024-01-15", "Status": "Resolved"},
            {"Type": "Phishing", "Severity": "Medium", "Date": "2024-01-14", "Status": "In Progress"},
            {"Type": "Unauthorized Access", "Severity": "Critical", "Date": "2024-01-13", "Status": "Resolved"}
        ]
        
        for incident in incidents_data:
            with st.container():
                col1, col2, col3, col4 = st.columns([2,1,1,1])
                with col1:
                    st.write(f"**{incident['Type']}**")
                with col2:
                    st.write(incident['Severity'])
                with col3:
                    st.write(incident['Date'])
                with col4:
                    st.write(incident['Status'])
                st.divider()
    
    def incident_creator_page(self):
        st.title("📝 Incident Report Creator")
        
        # Incident details
        col1, col2 = st.columns(2)
        with col1:
            incident_type = st.selectbox("Incident Type", list(settings.INCIDENT_TEMPLATES.keys()))
            severity = st.selectbox("Severity Level", ["Low", "Medium", "High", "Critical"])
        with col2:
            reporter_name = st.text_input("Reporter Name")
            date_detected = st.date_input("Date Detected")
        
        # Log data input
        st.subheader("🔍 Security Log Data")
        log_input_method = st.radio("Input Method", ["Upload JSON", "Paste Data", "Sample Data"])
        
        log_data = self._get_log_data(log_input_method)
        
        if st.button("🚀 Generate AI Analysis", type="primary") and log_data:
            with st.spinner("AI analyzing incident data..."):
                try:
                    result = self.workflow.process_incident(log_data, incident_type)
                    st.session_state.analysis_result = result
                    st.success("Analysis complete!")
                    
                    # Display results
                    self._display_analysis_results(result)
                    
                except Exception as e:
                    st.error(f"Analysis failed: {str(e)}")
    
    def report_generator_page(self):
        st.title("📊 Report Generator")
        
        if 'analysis_result' not in st.session_state:
            st.warning("Please complete incident analysis first")
            return
        
        result = st.session_state.analysis_result
        
        # Display preview of the analysis
        st.subheader("📋 Analysis Preview")
        with st.expander("View Analysis Data"):
            st.json(result)
        
        # Report customization
        st.subheader("Report Options")
        col1, col2 = st.columns(2)
        with col1:
            compliance_standard = st.selectbox("Compliance Standard", settings.COMPLIANCE_STANDARDS)
        with col2:
            report_format = st.selectbox("Report Format", ["Detailed", "Executive Summary", "Technical Only"])
        
        # Generate PDF
        if st.button("📄 Generate PDF Report", type="primary"):
            with st.spinner("Generating PDF report..."):
                try:
                    # Prepare report data
                    report_data = {
                        "incident_type": result.get("incident_type", "Unknown"),
                        "impact_level": result.get("impact_level", "Unknown"),
                        "compliance_standard": compliance_standard,
                        "report_sections": result.get("report_sections", {}),
                        "log_analysis": result.get("log_analysis", {}),
                        "impact_assessment": result.get("impact_assessment", {}),
                        "threat_correlation": result.get("threat_correlation", {})
                    }
                    
                    # Create outputs directory if not exists
                    os.makedirs("outputs/reports", exist_ok=True)
                    filename = f"incident_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
                    output_path = f"outputs/reports/{filename}"
                    
                    # Generate PDF and check if successful
                    success = self.pdf_gen.generate_incident_report(report_data, output_path)
                    
                    if success:
                        st.success("✅ PDF report generated successfully!")
                        
                        # Provide download link
                        with open(output_path, "rb") as file:
                            st.download_button(
                                label="⬇️ Download PDF Report",
                                data=file,
                                file_name=filename,
                                mime="application/pdf"
                            )
                    else:
                        st.error("❌ Failed to generate PDF report. Check console for details.")
                        
                except Exception as e:
                    st.error(f"❌ Failed to generate PDF: {str(e)}")
                    st.info("Check the console for detailed error information.")
    
    def analytics_page(self):
        st.title("📈 Incident Analytics")
        
        # Simple analytics without plotly/pandas
        st.subheader("Incident Distribution")
        
        incident_types = ["Malware", "Phishing", "DDoS", "Unauthorized Access"]
        counts = [12, 8, 5, 3]
        
        for i, incident_type in enumerate(incident_types):
            st.write(f"{incident_type}: {'█' * counts[i]} ({counts[i]} incidents)")
        
        st.subheader("Severity Breakdown")
        severity_data = {"Critical": 2, "High": 8, "Medium": 10, "Low": 4}
        
        for severity, count in severity_data.items():
            st.write(f"{severity}: {'█' * count} ({count} incidents)")
    
    def _get_log_data(self, input_method):
        if input_method == "Upload JSON":
            uploaded_file = st.file_uploader("Upload security logs", type=['json'])
            if uploaded_file:
                return json.load(uploaded_file)
        
        elif input_method == "Paste Data":
            log_text = st.text_area("Paste JSON log data", height=200)
            if log_text:
                try:
                    return json.loads(log_text)
                except json.JSONDecodeError:
                    st.error("Invalid JSON format")
        
        else:  # Sample Data
            sample_data = {
                "timestamp": "2024-01-15T10:30:00Z",
                "source_ip": "192.168.1.100",
                "destination_ip": "10.0.0.50",
                "event_type": "malware_detection",
                "severity": "high",
                "description": "Potential malware activity detected",
                "user": "jsmith",
                "system": "workstation-05"
            }
            st.json(sample_data)
            return sample_data
        
        return None
    
    def _display_analysis_results(self, result):
        st.subheader("🤖 AI Analysis Results")
        
        tabs = st.tabs(["Executive Summary", "Technical Details", "Impact", "Remediation"])
        
        with tabs[0]:
            st.write(result.get('report_sections', {}).get('executive_summary', 'No summary generated'))
        
        with tabs[1]:
            st.write(result.get('report_sections', {}).get('technical_details', 'No technical details'))
        
        with tabs[2]:
            st.write(f"Impact Level: {result.get('impact_level', 'Unknown')}")
            st.write(result.get('log_analysis', {}))
        
        with tabs[3]:
            st.write(result.get('report_sections', {}).get('remediation', 'No remediation steps'))
    
    def run(self):
        # Sidebar navigation
        st.sidebar.title("Navigation")
        pages = {
            "Dashboard": "dashboard",
            "Incident Creator": "incident_creator", 
            "Report Generator": "report_generator",
            "Analytics": "analytics"
        }
        
        if 'current_page' not in st.session_state:
            st.session_state.current_page = "dashboard"
        
        selected_page = st.sidebar.radio("Go to", list(pages.keys()))
        st.session_state.current_page = pages[selected_page]
        
        # Page routing
        if st.session_state.current_page == "dashboard":
            self.dashboard_page()
        elif st.session_state.current_page == "incident_creator":
            self.incident_creator_page()
        elif st.session_state.current_page == "report_generator":
            self.report_generator_page()
        elif st.session_state.current_page == "analytics":
            self.analytics_page()

if __name__ == "__main__":
    app = CyberSecApp()
    app.run()   
    
    