import os
import openai
from typing import Dict, Optional
import json

class CoverLetterGenerator:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            self.openai_client = openai.OpenAI(api_key=api_key)  # pylint: disable=no-member
        else:
            self.openai_client = None
    
    async def generate_cover_letter(self, resume_text: str, job_info: Dict) -> Dict:
        """
        Generate a custom cover letter using GPT-4 based on resume and job info
        """
        if not self.openai_client:
            return {
                "success": False,
                "cover_letter": "OpenAI API key not configured",
                "error": "Missing OpenAI API key"
            }
        
        try:
            # Extract key information
            job_title = job_info.get("title", "the position")
            company_name = job_info.get("company", "your company")
            job_description = job_info.get("description", "")
            
            # Create the prompt for GPT-4
            prompt = f"""
            You are an expert cover letter writer. Create a compelling, personalized cover letter for the following job:

            Job Title: {job_title}
            Company: {company_name}
            Job Description: {job_description}

            Resume Summary: {resume_text[:2000]}  # Limit resume text to avoid token limits

            Requirements:
            1. Make it specific to this job and company
            2. Highlight relevant skills from the resume that match the job requirements
            3. Show enthusiasm and genuine interest in the company
            4. Keep it professional but engaging
            5. Include a clear call to action
            6. Format it as a proper business letter
            7. Keep it between 200-300 words

            Return only the cover letter text, no additional formatting or explanations.
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert cover letter writer who creates compelling, personalized cover letters."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            cover_letter = response.choices[0].message.content.strip()
            
            return {
                "success": True,
                "cover_letter": cover_letter,
                "job_title": job_title,
                "company_name": company_name
            }
            
        except Exception as e:
            return {
                "success": False,
                "cover_letter": "Failed to generate cover letter",
                "error": str(e)
            }
    
    async def analyze_resume(self, resume_text: str) -> Dict:
        """
        Analyze resume and extract key information
        """
        if not self.openai_client:
            return {"error": "OpenAI API key not configured"}
        
        try:
            prompt = f"""
            Analyze this resume and extract key information in JSON format:
            
            Resume: {resume_text[:3000]}
            
            Return a JSON object with:
            - name: Full name
            - email: Email address
            - phone: Phone number
            - skills: Array of technical skills
            - experience: Array of work experience (title, company, duration)
            - education: Array of education (degree, institution, year)
            - summary: Professional summary
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a resume parser. Extract key information and return valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=800,
                temperature=0.3
            )
            
            try:
                parsed_data = json.loads(response.choices[0].message.content)
                return {"success": True, "data": parsed_data}
            except json.JSONDecodeError:
                return {"success": False, "error": "Failed to parse resume data"}
                
        except Exception as e:
            return {"success": False, "error": str(e)} 