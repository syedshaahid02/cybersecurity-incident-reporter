from fpdf import FPDF
from datetime import datetime
import os
import json

class PDFReportGenerator:
    def __init__(self):
        self.pdf = FPDF()
        
    def generate_incident_report(self, report_data, output_path):
        try:
            self.pdf = FPDF()
            self.pdf.add_page()
            
            # Set margins
            self.pdf.set_left_margin(10)
            self.pdf.set_right_margin(10)
            self.pdf.set_auto_page_break(auto=True, margin=15)
            
            # Header
            self._add_header(report_data)
            
            # Get report sections safely
            report_sections = report_data.get('report_sections', {})
            
            # Executive Summary
            exec_summary = self._safe_get_text(report_sections, 'executive_summary', 'No executive summary available.')
            self._add_section("Executive Summary", exec_summary)
            
            # Technical Details
            tech_details = self._safe_get_text(report_sections, 'technical_details', 'No technical details available.')
            self._add_section("Technical Details", tech_details)
            
            # Impact Assessment
            impact_data = report_data.get('impact_assessment', {})
            impact_text = self._format_dict_to_text(impact_data, "Impact Assessment")
            self._add_section("Impact Assessment", impact_text)
            
            # Remediation Steps
            remediation = self._safe_get_text(report_sections, 'remediation', 'No remediation steps available.')
            self._add_section("Remediation Steps", remediation)
            
            # Recommendations
            recommendations = self._safe_get_text(report_sections, 'recommendations', 'No recommendations available.')
            self._add_section("Security Recommendations", recommendations)
            
            # Log Analysis
            log_analysis = report_data.get('log_analysis', {})
            log_text = self._format_dict_to_text(log_analysis, "Log Analysis")
            self._add_section("Log Analysis", log_text)
            
            # Compliance Section
            compliance_text = f"Compliance Standard: {report_data.get('compliance_standard', 'NIST')}\n\nGenerated for audit and compliance review."
            self._add_section("Compliance & Audit Notes", compliance_text)
            
            self.pdf.output(output_path)
            return True
            
        except Exception as e:
            print(f"PDF Generation Error: {str(e)}")
            return False
    
    def _add_header(self, report_data):
        self.pdf.set_font('Helvetica', 'B', 16)
        self.pdf.cell(0, 10, 'SECURITY INCIDENT REPORT', 0, 1, 'C')
        self.pdf.ln(8)
        
        self.pdf.set_font('Helvetica', '', 12)
        self.pdf.cell(0, 8, f'Incident Type: {report_data.get("incident_type", "Unknown")}', 0, 1)
        self.pdf.cell(0, 8, f'Severity: {report_data.get("impact_level", "Unknown")}', 0, 1)
        self.pdf.cell(0, 8, f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M")}', 0, 1)
        self.pdf.cell(0, 8, f'Compliance: {report_data.get("compliance_standard", "NIST")}', 0, 1)
        self.pdf.ln(10)
    
    def _add_section(self, title, content):
        # Add section title
        self.pdf.set_font('Helvetica', 'B', 14)
        self.pdf.cell(0, 10, title, 0, 1)
        self.pdf.ln(2)
        
        # Add section content
        self.pdf.set_font('Helvetica', '', 11)
        
        # Ensure content is string and clean it
        if not isinstance(content, str):
            content = str(content)
        
        # Remove any problematic characters and clean the text
        content = self._clean_text(content)
        
        # Use multi_cell for automatic text wrapping
        self.pdf.multi_cell(0, 6, content)
        self.pdf.ln(8)
    
    def _clean_text(self, text):
        """Clean text to remove problematic characters"""
        # Replace problematic characters
        replacements = {
            '•': '-',
            '→': '->',
            '—': '-',
            '–': '-',
            '“': '"',
            '”': '"',
            '‘': "'",
            '’': "'",
            '…': '...'
        }
        
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        # Remove any other non-printable characters except basic ones
        import string
        printable = set(string.printable)
        text = ''.join(filter(lambda x: x in printable, text))
        
        return text
    
    def _safe_get_text(self, data_dict, key, default):
        """Safely get text from dictionary, handling different data types"""
        value = data_dict.get(key, default)
        if isinstance(value, dict):
            return self._format_dict_to_text(value, key)
        elif isinstance(value, list):
            return '\n'.join([str(item) for item in value])
        else:
            return str(value)
    
    def _format_dict_to_text(self, data, section_name):
        """Convert dictionary to readable text format"""
        if isinstance(data, str):
            return data
        elif isinstance(data, dict):
            if not data:
                return f"No {section_name.lower()} data available."
            
            lines = [f"{section_name} Results:"]
            for key, value in data.items():
                formatted_key = key.replace('_', ' ').title()
                if isinstance(value, dict):
                    lines.append(f"  {formatted_key}:")
                    for sub_key, sub_value in value.items():
                        lines.append(f"    {sub_key.replace('_', ' ').title()}: {sub_value}")
                elif isinstance(value, list):
                    lines.append(f"  {formatted_key}:")
                    for item in value:
                        lines.append(f"    - {item}")
                else:
                    lines.append(f"  {formatted_key}: {value}")
            return '\n'.join(lines)
        else:
            return str(data)
        
        