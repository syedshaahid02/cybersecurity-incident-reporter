import google.generativeai as genai
from config.settings import settings
import json

class LLMProcessor:
    def __init__(self):
        genai.configure(api_key=settings.GOOGLE_API_KEY)
        self.model = genai.GenerativeModel(settings.MODEL_NAME)
    
    def analyze_logs(self, log_data, incident_type):
        prompt = f"""
        Analyze these security logs for {incident_type} incident:
        {json.dumps(log_data, indent=2)}
        
        Provide JSON response with:
        1. key_findings: List key security findings
        2. severity: Low/Medium/High/Critical
        3. potential_impact: Business impact description
        4. immediate_actions: List of containment steps
        5. confidence_level: High/Medium/Low
        
        Return valid JSON only.
        """
        
        try:
            response = self.model.generate_content(prompt)
            return self._parse_json_response(response.text)
        except Exception as e:
            return {
                "key_findings": ["Analysis failed"],
                "severity": "Unknown", 
                "potential_impact": "Unable to assess",
                "immediate_actions": ["Review logs manually"],
                "confidence_level": "Low",
                "error": str(e)
            }
    
    def generate_report_sections(self, analysis_data, template_type):
        """Generate comprehensive report sections"""
        
        executive_prompt = f"""
        Create an executive summary for a {template_type} security incident.
        Data: {json.dumps(analysis_data, indent=2)}
        
        Include:
        - Brief incident overview
        - Business impact
        - Key findings
        - Immediate actions taken
        - Keep it concise for management
        """
        
        technical_prompt = f"""
        Provide technical details for {template_type} incident:
        {json.dumps(analysis_data, indent=2)}
        
        Include:
        - Attack timeline
        - Technical indicators
        - Affected systems
        - Forensic findings
        """
        
        remediation_prompt = f"""
        Provide remediation steps for {template_type} incident:
        {json.dumps(analysis_data, indent=2)}
        
        Include:
        - Immediate containment
        - System recovery
        - Preventive measures
        - Security controls to implement
        """
        
        sections = {}
        
        try:
            # Generate each section
            sections["executive_summary"] = self.model.generate_content(executive_prompt).text
            sections["technical_details"] = self.model.generate_content(technical_prompt).text  
            sections["remediation"] = self.model.generate_content(remediation_prompt).text
            sections["recommendations"] = self._generate_recommendations(analysis_data)
            
        except Exception as e:
            sections = {
                "executive_summary": f"Error generating report: {str(e)}",
                "technical_details": "Technical details unavailable",
                "remediation": "Remediation steps unavailable", 
                "recommendations": "Recommendations unavailable"
            }
            
        return sections
    
    def _generate_recommendations(self, analysis_data):
        """Generate security recommendations"""
        prompt = f"""
        Based on this security incident analysis, provide 5-7 specific security recommendations:
        {json.dumps(analysis_data, indent=2)}
        
        Focus on:
        - Technical controls
        - Process improvements  
        - Training needs
        - Monitoring enhancements
        """
        
        try:
            return self.model.generate_content(prompt).text
        except:
            return "Implement additional security controls and monitoring."
    
    def _parse_json_response(self, text):
        """Extract JSON from response text"""
        try:
            # Try to find JSON in the response
            start = text.find('{')
            end = text.rfind('}') + 1
            if start != -1 and end != 0:
                json_str = text[start:end]
                return json.loads(json_str)
            else:
                return {"content": text}
        except:
            return {"content": text}