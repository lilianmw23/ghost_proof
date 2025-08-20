import openai
import os
from typing import Dict, List

class CrewService:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            self.openai_client = openai.OpenAI(api_key=api_key)  # pylint: disable=no-member
            self.initialized = True
        else:
            self.initialized = False
            print("OpenAI API key not configured for CrewAI")
    
    async def create_job_application_crew(self, job_info: Dict, resume_data: Dict) -> Dict:
        """
        Create a simplified multi-agent workflow for job application
        """
        if not self.initialized:
            return {"error": "CrewAI not initialized"}
        
        try:
            # Create a comprehensive prompt for the application workflow
            prompt = f"""
            You are an expert job application team with three roles:
            
            1. RESEARCH ANALYST: Analyze the job requirements and company
            2. COVER LETTER WRITER: Create compelling cover letters
            3. APPLICATION STRATEGIST: Develop application strategy
            
            Job Information:
            - Title: {job_info.get('title', 'Unknown')}
            - Company: {job_info.get('company', 'Unknown')}
            - Description: {job_info.get('description', '')}
            
            Resume Data: {resume_data.get('resume_text', '')[:1000]}
            
            Please provide:
            
            RESEARCH ANALYSIS:
            - Key requirements and qualifications
            - Company culture and values
            - Industry trends and challenges
            - Potential interview questions
            - Salary expectations
            
            COVER LETTER:
            - Personalized to the specific role and company
            - Highlight relevant skills and experience
            - Show enthusiasm and cultural fit
            - Include specific examples
            - Professional but engaging tone
            - Clear call to action
            
            APPLICATION STRATEGY:
            - Best application timing
            - Follow-up strategy
            - Interview preparation tips
            - Networking opportunities
            - Alternative approaches if needed
            
            Format your response with clear sections for each role.
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert job application team with multiple specialized roles."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1500,
                temperature=0.7
            )
            
            result_text = response.choices[0].message.content
            
            # Parse the response into sections
            sections = self._parse_crew_response(result_text)
            
            return {
                "success": True,
                "research": sections.get("research", ""),
                "cover_letter": sections.get("cover_letter", ""),
                "strategy": sections.get("strategy", ""),
                "full_result": result_text
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    async def create_job_validation_crew(self, job_url: str) -> Dict:
        """
        Create a simplified validation workflow
        """
        if not self.initialized:
            return {"error": "CrewAI not initialized"}
        
        try:
            prompt = f"""
            You are an expert job validation team analyzing: {job_url}
            
            Please provide comprehensive analysis in these areas:
            
            SCRAPED DATA:
            - Job title and requirements
            - Company information
            - Salary range (if available)
            - Application process
            - Company reviews and ratings
            - Similar positions in the market
            
            VALIDATION ANALYSIS:
            - Red flags (fake job indicators)
            - Company legitimacy
            - Job posting quality
            - Application process legitimacy
            - Ghost job indicators
            - Overall risk assessment
            
            MARKET ANALYSIS:
            - Market demand for this role
            - Salary competitiveness
            - Industry trends
            - Career growth potential
            - Company stability and growth
            - Alternative opportunities
            
            Format your response with clear sections for each analysis area.
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert job validation and market analysis team."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1500,
                temperature=0.7
            )
            
            result_text = response.choices[0].message.content
            
            # Parse the response into sections
            sections = self._parse_crew_response(result_text)
            
            return {
                "success": True,
                "scraped_data": sections.get("scraped_data", ""),
                "validation": sections.get("validation", ""),
                "market_analysis": sections.get("market_analysis", ""),
                "full_result": result_text
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def _parse_crew_response(self, response_text: str) -> Dict:
        """
        Parse the crew response into sections
        """
        sections = {}
        current_section = ""
        current_content = []
        
        lines = response_text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Check for section headers
            if any(keyword in line.upper() for keyword in ['RESEARCH', 'COVER LETTER', 'STRATEGY', 'SCRAPED DATA', 'VALIDATION', 'MARKET ANALYSIS']):
                # Save previous section
                if current_section and current_content:
                    sections[current_section.lower().replace(' ', '_')] = '\n'.join(current_content).strip()
                
                # Start new section
                current_section = line
                current_content = []
            else:
                current_content.append(line)
        
        # Save last section
        if current_section and current_content:
            sections[current_section.lower().replace(' ', '_')] = '\n'.join(current_content).strip()
        
        return sections 