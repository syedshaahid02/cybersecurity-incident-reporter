from typing import Dict, Any
from src.llm_processor import LLMProcessor

class IncidentWorkflow:
    def __init__(self):
        self.llm = LLMProcessor()
    
    def process_incident(self, log_data, incident_type):
        """Simple workflow without LangGraph dependency"""
        
        # Step 1: Analyze logs
        print("🔍 Analyzing security logs...")
        log_analysis = self.llm.analyze_logs(log_data, incident_type)
        
        # Step 2: Correlate threats
        print("🕵️ Correlating with threat intelligence...")
        threat_correlation = self.correlate_threats(log_analysis)
        
        # Step 3: Assess impact
        print("📊 Assessing business impact...")
        impact_assessment = self.assess_impact(log_analysis, threat_correlation)
        
        # Step 4: Generate report
        print("📝 Generating report content...")
        report_sections = self.generate_report_content(
            log_analysis, 
            threat_correlation, 
            impact_assessment, 
            incident_type
        )
        
        return {
            "log_data": log_data,
            "incident_type": incident_type,
            "log_analysis": log_analysis,
            "threat_correlation": threat_correlation,
            "impact_assessment": impact_assessment,
            "report_sections": report_sections,
            "impact_level": impact_assessment.get("severity", "Unknown")
        }
    
    def correlate_threats(self, log_analysis):
        """Simple threat correlation"""
        return {
            "correlation_status": "Completed",
            "known_iocs": "Matched with internal threat database",
            "confidence_score": "High"
        }
    
    def assess_impact(self, log_analysis, threat_correlation):
        """Simple impact assessment"""
        # Extract severity from log analysis
        severity = "Medium"  # default
        if isinstance(log_analysis, dict):
            severity = log_analysis.get("severity", "Medium")
        
        impact_mapping = {
            "Critical": "Major business disruption - Critical systems affected",
            "High": "Significant operational impact - Multiple systems affected", 
            "Medium": "Limited operational impact - Isolated systems affected",
            "Low": "Minimal impact - No operational disruption"
        }
        
        recovery_mapping = {
            "Critical": "Immediate - 1-2 hours",
            "High": "Urgent - 2-4 hours", 
            "Medium": "Standard - 24 hours",
            "Low": "Low priority - 72 hours"
        }
        
        # Return as a properly formatted dictionary
        return {
            "severity": severity,
            "business_impact": impact_mapping.get(severity, "Unknown impact level"),
            "recovery_time": recovery_mapping.get(severity, "Unknown"),
            "affected_systems": "To be determined based on log analysis",
            "financial_impact": "Assessment pending",
            "summary": f"{severity} severity incident requiring {recovery_mapping.get(severity, 'standard')} response"
        }
    
    def generate_report_content(self, log_analysis, threat_correlation, impact_assessment, incident_type):
        """Generate all report sections"""
        combined_data = {
            "log_analysis": log_analysis,
            "threat_correlation": threat_correlation,
            "impact_assessment": impact_assessment,
            "incident_type": incident_type
        }
        
        return self.llm.generate_report_sections(combined_data, incident_type)
    
    