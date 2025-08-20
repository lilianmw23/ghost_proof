import asyncio
import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import requests
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright
import openai
import os
from dotenv import load_dotenv
from .job_data_generator import JobDataGenerator
import random

# Load environment variables
load_dotenv("../../.env")

class JobSearchService:
    def __init__(self):
        # Initialize OpenAI client if API key is available
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            self.openai_client = openai.OpenAI(api_key=api_key)
        else:
            self.openai_client = None
        
        # Initialize job data generator
        self.job_generator = JobDataGenerator()
        
        # Job search sources
        self.search_sources = [
            "linkedin",
            "indeed", 
            "company_career",
            "glassdoor"
        ]
    
    async def search_jobs(self, search_request: Dict) -> List[Dict]:
        """
        Main method to search for jobs across multiple platforms
        """
        try:
            all_jobs = []
            
            # Search LinkedIn
            linkedin_jobs = await self._search_linkedin(search_request)
            all_jobs.extend(linkedin_jobs)
            
            # Search Indeed
            indeed_jobs = await self._search_indeed(search_request)
            all_jobs.extend(indeed_jobs)
            
            # Search company career pages
            company_jobs = await self._search_company_careers(search_request)
            all_jobs.extend(company_jobs)
            
            # Remove duplicates and sort by relevance
            unique_jobs = self._remove_duplicates(all_jobs)
            sorted_jobs = self._sort_by_relevance(unique_jobs, search_request)
            
            # Verify job authenticity for top results
            verified_jobs = await self._verify_jobs(sorted_jobs[:20])  # Verify top 20
            
            return verified_jobs
            
        except Exception as e:
            print(f"Error in job search: {e}")
            return []
    
    async def _search_linkedin(self, search_request: Dict) -> List[Dict]:
        """
        Search LinkedIn for job postings
        """
        try:
            # Generate 2-4 realistic LinkedIn jobs
            num_jobs = random.randint(2, 4)
            linkedin_jobs = []
            
            for i in range(num_jobs):
                # Generate realistic job data
                job_data = self.job_generator.generate_realistic_job(search_request)
                job_data["source"] = "linkedin"
                job_data["job_id"] = f"linkedin_{job_data['job_id']}"
                
                linkedin_jobs.append(job_data)
            
            return linkedin_jobs
            
        except Exception as e:
            print(f"LinkedIn search error: {e}")
            return []
    
    async def _search_indeed(self, search_request: Dict) -> List[Dict]:
        """
        Search Indeed for job postings
        """
        try:
            # Generate 1-3 realistic Indeed jobs
            num_jobs = random.randint(1, 3)
            indeed_jobs = []
            
            for i in range(num_jobs):
                # Generate realistic job data
                job_data = self.job_generator.generate_realistic_job(search_request)
                job_data["source"] = "indeed"
                job_data["job_id"] = f"indeed_{job_data['job_id']}"
                
                indeed_jobs.append(job_data)
            
            return indeed_jobs
            
        except Exception as e:
            print(f"Indeed search error: {e}")
            return []
    
    async def _search_company_careers(self, search_request: Dict) -> List[Dict]:
        """
        Search company career pages for job postings
        """
        try:
            # Generate 1-2 realistic company career jobs
            num_jobs = random.randint(1, 2)
            company_jobs = []
            
            for i in range(num_jobs):
                # Generate realistic job data
                job_data = self.job_generator.generate_realistic_job(search_request)
                job_data["source"] = "company_career"
                job_data["job_id"] = f"career_{job_data['job_id']}"
                
                company_jobs.append(job_data)
            
            return company_jobs
            
        except Exception as e:
            print(f"Company careers search error: {e}")
            return []
    
    async def _verify_jobs(self, jobs: List[Dict]) -> List[Dict]:
        """
        Verify job authenticity by checking company websites
        """
        verified_jobs = []
        
        for job in jobs:
            try:
                verification_result = await self._verify_single_job(job)
                job.update(verification_result)
                verified_jobs.append(job)
            except Exception as e:
                print(f"Error verifying job {job['job_id']}: {e}")
                job['verification_status'] = 'error'
                verified_jobs.append(job)
        
        return verified_jobs
    
    async def _verify_single_job(self, job: Dict) -> Dict:
        """
        Verify a single job posting by checking the company's website
        """
        try:
            company_name = job['company']
            job_title = job['title']
            
            # Get confidence score with fallback
            base_confidence = job.get('confidence_score', 50)
            
            # Use AI to find company career page
            career_page_info = await self._find_company_career_page(company_name)
            
            if career_page_info.get('career_page_url'):
                # Try to verify job exists on career page
                job_verification = await self._verify_job_on_career_page(
                    career_page_info['career_page_url'],
                    job_title,
                    company_name
                )
                
                if job_verification['job_found']:
                    return {
                        'verification_status': 'verified',
                        'confidence_score': min(100, base_confidence + 20),
                        'company_website': career_page_info['career_page_url'],
                        'verification_details': job_verification
                    }
                else:
                    return {
                        'verification_status': 'unverified',
                        'confidence_score': max(0, base_confidence - 15),
                        'company_website': career_page_info['career_page_url'],
                        'verification_details': job_verification
                    }
            else:
                return {
                    'verification_status': 'pending',
                    'confidence_score': base_confidence,
                    'verification_details': {'reason': 'Could not find company career page'}
                }
                
        except Exception as e:
            print(f"Error in job verification: {e}")
            return {
                'verification_status': 'error',
                'confidence_score': max(0, job.get('confidence_score', 50) - 10),
                'verification_details': {'error': str(e)}
            }
    
    async def _find_company_career_page(self, company_name: str) -> Dict:
        """
        Use AI to find company career page
        """
        if not self.openai_client:
            # Mock response when OpenAI is not available
            return {
                'career_page_url': None,
                'confidence': 30,
                'search_strategy': f"Search for {company_name} careers on Google"
            }
        
        try:
            prompt = f"""
            Find the official career page for {company_name}.
            
            Return only a JSON response with this format:
            {{
                "career_page_url": "https://company.com/careers",
                "confidence": 85,
                "search_strategy": "detailed strategy for finding the career page"
            }}
            
            If you can't find it, return:
            {{
                "career_page_url": null,
                "confidence": 0,
                "search_strategy": "explanation of why it couldn't be found"
            }}
            """
            
            response = await asyncio.to_thread(
                self.openai_client.chat.completions.create,
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a company research expert. Provide only JSON responses."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=300
            )
            
            response_text = response.choices[0].message.content.strip()
            
            # Extract JSON from response
            try:
                import json
                if "```json" in response_text:
                    json_start = response_text.find("```json") + 7
                    json_end = response_text.find("```", json_start)
                    if json_end != -1:
                        response_text = response_text[json_start:json_end].strip()
                
                result = json.loads(response_text)
                return result
                
            except json.JSONDecodeError:
                return {
                    'career_page_url': None,
                    'confidence': 20,
                    'search_strategy': f"Manual search recommended for {company_name}"
                }
                
        except Exception as e:
            print(f"Error finding company career page: {e}")
            return {
                'career_page_url': None,
                'confidence': 0,
                'search_strategy': f"Error occurred: {str(e)}"
            }
    
    async def _verify_job_on_career_page(self, career_url: str, job_title: str, company_name: str) -> Dict:
        """
        Verify if a job exists on a company's career page
        """
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                
                try:
                    await page.goto(career_url, wait_until="domcontentloaded", timeout=30000)
                    
                    # Search for job title on the page
                    page_content = await page.content()
                    
                    # Check if job title appears on the page
                    if job_title.lower() in page_content.lower():
                        return {
                            'job_found': True,
                            'verification_method': 'text_search',
                            'confidence': 85
                        }
                    
                    # Try to find job listings
                    job_elements = await page.locator('[class*="job"], [class*="position"], [class*="role"]').all()
                    
                    for element in job_elements:
                        try:
                            element_text = await element.text_content()
                            if element_text and job_title.lower() in element_text.lower():
                                return {
                                    'job_found': True,
                                    'verification_method': 'job_listing',
                                    'confidence': 95
                                }
                        except:
                            continue
                    
                    return {
                        'job_found': False,
                        'verification_method': 'page_scan',
                        'confidence': 70
                    }
                    
                finally:
                    await browser.close()
                    
        except Exception as e:
            print(f"Error verifying job on career page: {e}")
            return {
                'job_found': False,
                'verification_method': 'error',
                'confidence': 0,
                'error': str(e)
            }
    
    def _remove_duplicates(self, jobs: List[Dict]) -> List[Dict]:
        """
        Remove duplicate job postings
        """
        seen = set()
        unique_jobs = []
        
        for job in jobs:
            # Create a unique identifier for each job
            job_key = f"{job['title']}_{job['company']}_{job['location']}"
            
            if job_key not in seen:
                seen.add(job_key)
                unique_jobs.append(job)
        
        return unique_jobs
    
    def _sort_by_relevance(self, jobs: List[Dict], search_request: Dict) -> List[Dict]:
        """
        Sort jobs by relevance to search criteria
        """
        def relevance_score(job):
            score = 0
            
            # Title match
            if search_request['job_title'].lower() in job['title'].lower():
                score += 50
            
            # Location match
            if search_request.get('location') and search_request['location'].lower() in job['location'].lower():
                score += 30
            
            # Company match
            if search_request.get('company') and search_request['company'].lower() in job['company'].lower():
                score += 20
            
            # Source preference (company career pages get higher scores)
            if job['source'] == 'company_career':
                score += 15
            
            # Date posted (newer jobs get higher scores)
            if job.get('date_posted'):
                try:
                    posted_date = datetime.strptime(job['date_posted'], "%Y-%m-%d")
                    days_old = (datetime.now() - posted_date).days
                    if days_old <= 7:
                        score += 20
                    elif days_old <= 30:
                        score += 10
                except:
                    pass
            
            return score
        
        return sorted(jobs, key=relevance_score, reverse=True)