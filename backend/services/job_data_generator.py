import random
from typing import Dict, List
from datetime import datetime, timedelta

class JobDataGenerator:
    def __init__(self):
        # Real company data with actual career pages
        self.companies = {
            "amazon": {
                "name": "Amazon",
                "career_page": "https://www.amazon.jobs",
                "domains": ["aws.amazon.com", "amazon.com"],
                "locations": ["Seattle, WA", "New York, NY", "San Francisco, CA", "Austin, TX", "Remote"],
                "industries": ["E-commerce", "Cloud Computing", "AI/ML", "Logistics"],
                "company_size": "1M+ employees"
            },
            "google": {
                "name": "Google",
                "career_page": "https://careers.google.com",
                "domains": ["google.com", "alphabet.com"],
                "locations": ["Mountain View, CA", "San Francisco, CA", "New York, NY", "Seattle, WA", "Remote"],
                "industries": ["Technology", "AI/ML", "Search", "Cloud"],
                "company_size": "150K+ employees"
            },
            "microsoft": {
                "name": "Microsoft",
                "career_page": "https://careers.microsoft.com",
                "domains": ["microsoft.com", "azure.com"],
                "locations": ["Redmond, WA", "Seattle, WA", "San Francisco, CA", "New York, NY", "Remote"],
                "industries": ["Technology", "Cloud Computing", "Software", "AI"],
                "company_size": "220K+ employees"
            },
            "apple": {
                "name": "Apple",
                "career_page": "https://jobs.apple.com",
                "domains": ["apple.com"],
                "locations": ["Cupertino, CA", "San Francisco, CA", "Austin, TX", "New York, NY", "Remote"],
                "industries": ["Technology", "Hardware", "Software", "Design"],
                "company_size": "160K+ employees"
            },
            "meta": {
                "name": "Meta",
                "career_page": "https://careers.meta.com",
                "domains": ["meta.com", "facebook.com", "instagram.com"],
                "locations": ["Menlo Park, CA", "San Francisco, CA", "New York, NY", "Seattle, WA", "Remote"],
                "industries": ["Social Media", "Technology", "AI/ML", "VR/AR"],
                "company_size": "87K+ employees"
            },
            "netflix": {
                "name": "Netflix",
                "career_page": "https://jobs.netflix.com",
                "domains": ["netflix.com"],
                "locations": ["Los Gatos, CA", "Los Angeles, CA", "New York, NY", "Remote"],
                "industries": ["Entertainment", "Streaming", "Technology", "Content"],
                "company_size": "12K+ employees"
            },
            "uber": {
                "name": "Uber",
                "career_page": "https://www.uber.com/careers",
                "domains": ["uber.com"],
                "locations": ["San Francisco, CA", "New York, NY", "Seattle, WA", "Austin, TX", "Remote"],
                "industries": ["Transportation", "Technology", "Mobility", "AI/ML"],
                "company_size": "32K+ employees"
            },
            "airbnb": {
                "name": "Airbnb",
                "career_page": "https://careers.airbnb.com",
                "domains": ["airbnb.com"],
                "locations": ["San Francisco, CA", "New York, NY", "Seattle, WA", "Remote"],
                "industries": ["Travel", "Technology", "Hospitality", "Marketplace"],
                "company_size": "6K+ employees"
            },
            "stripe": {
                "name": "Stripe",
                "career_page": "https://stripe.com/jobs",
                "domains": ["stripe.com"],
                "locations": ["San Francisco, CA", "New York, NY", "Seattle, WA", "Remote"],
                "industries": ["Fintech", "Payments", "Technology", "API"],
                "company_size": "8K+ employees"
            },
            "snowflake": {
                "name": "Snowflake",
                "career_page": "https://careers.snowflake.com",
                "domains": ["snowflake.com"],
                "locations": ["San Mateo, CA", "San Francisco, CA", "New York, NY", "Seattle, WA", "Remote"],
                "industries": ["Cloud Computing", "Data", "Technology", "Analytics"],
                "company_size": "7K+ employees"
            }
        }
        
        # Real job titles by category
        self.job_titles = {
            "engineering": [
                "Software Engineer", "Senior Software Engineer", "Principal Software Engineer",
                "Frontend Engineer", "Backend Engineer", "Full Stack Engineer",
                "DevOps Engineer", "Site Reliability Engineer", "Data Engineer",
                "Machine Learning Engineer", "AI Engineer", "Research Engineer",
                "Mobile Engineer", "iOS Engineer", "Android Engineer",
                "QA Engineer", "Test Engineer", "Quality Assurance Engineer",
                "Security Engineer", "Infrastructure Engineer", "Platform Engineer"
            ],
            "data": [
                "Data Scientist", "Senior Data Scientist", "Principal Data Scientist",
                "Data Analyst", "Senior Data Analyst", "Business Intelligence Analyst",
                "Machine Learning Scientist", "AI Research Scientist", "Data Engineer",
                "Analytics Engineer", "Data Architect", "Data Product Manager"
            ],
            "product": [
                "Product Manager", "Senior Product Manager", "Principal Product Manager",
                "Product Owner", "Technical Product Manager", "Product Marketing Manager",
                "Product Designer", "UX Designer", "UI Designer", "Designer",
                "Product Operations Manager", "Product Strategy Manager"
            ],
            "design": [
                "Product Designer", "Senior Product Designer", "Principal Product Designer",
                "UX Designer", "UI Designer", "Visual Designer", "Interaction Designer",
                "Design Systems Designer", "Brand Designer", "Illustrator",
                "Motion Designer", "3D Designer", "Design Manager"
            ],
            "marketing": [
                "Marketing Manager", "Senior Marketing Manager", "Digital Marketing Manager",
                "Growth Marketing Manager", "Product Marketing Manager", "Content Marketing Manager",
                "Social Media Manager", "SEO Manager", "PPC Manager", "Marketing Analyst",
                "Brand Manager", "Communications Manager"
            ],
            "sales": [
                "Sales Representative", "Senior Sales Representative", "Sales Manager",
                "Account Executive", "Senior Account Executive", "Sales Director",
                "Business Development Representative", "Sales Operations Manager",
                "Customer Success Manager", "Partnership Manager"
            ]
        }
        
        # Real salary ranges by level and location
        self.salary_ranges = {
            "entry": {
                "remote": "$60,000 - $90,000",
                "bay_area": "$80,000 - $120,000",
                "nyc": "$75,000 - $110,000",
                "seattle": "$70,000 - $100,000",
                "austin": "$65,000 - $95,000",
                "other": "$60,000 - $90,000"
            },
            "mid": {
                "remote": "$90,000 - $150,000",
                "bay_area": "$120,000 - $200,000",
                "nyc": "$110,000 - $180,000",
                "seattle": "$100,000 - $160,000",
                "austin": "$95,000 - $150,000",
                "other": "$90,000 - $150,000"
            },
            "senior": {
                "remote": "$130,000 - $220,000",
                "bay_area": "$180,000 - $300,000",
                "nyc": "$160,000 - $280,000",
                "seattle": "$150,000 - $250,000",
                "austin": "$140,000 - $230,000",
                "other": "$130,000 - $220,000"
            },
            "executive": {
                "remote": "$200,000 - $400,000",
                "bay_area": "$300,000 - $600,000",
                "nyc": "$280,000 - $550,000",
                "seattle": "$250,000 - $500,000",
                "austin": "$230,000 - $450,000",
                "other": "$200,000 - $400,000"
            }
        }
        
        # Real job descriptions templates
        self.job_description_templates = {
            "software_engineer": [
                "Join our engineering team to build scalable, high-performance systems that serve millions of users worldwide. You'll work on cutting-edge technologies and collaborate with cross-functional teams to deliver exceptional products.",
                "We're looking for a talented engineer to help us architect and implement robust solutions. You'll be responsible for designing, developing, and maintaining critical infrastructure while mentoring junior developers.",
                "As part of our engineering organization, you'll tackle complex technical challenges and contribute to our mission of building the future. We value innovation, collaboration, and continuous learning."
            ],
            "data_scientist": [
                "Join our data science team to extract meaningful insights from vast amounts of data. You'll develop machine learning models, conduct statistical analysis, and help drive data-driven decision making across the organization.",
                "We're seeking a data scientist to help us unlock the value in our data. You'll work on predictive modeling, A/B testing, and developing algorithms that improve our products and user experience.",
                "As a data scientist, you'll collaborate with product and engineering teams to identify opportunities, design experiments, and build models that drive business impact."
            ],
            "product_manager": [
                "Join our product team to define and execute product strategy. You'll work closely with engineering, design, and business teams to build products that delight users and drive business growth.",
                "We're looking for a product manager to own the vision and roadmap for key product areas. You'll conduct user research, analyze market trends, and prioritize features that deliver maximum value.",
                "As a product manager, you'll be responsible for the entire product lifecycle, from ideation to launch. You'll collaborate with cross-functional teams to ensure successful product delivery."
            ]
        }
    
    def generate_realistic_job(self, search_request: Dict) -> Dict:
        """
        Generate a realistic job posting based on search criteria
        """
        job_title = search_request.get('job_title', 'Software Engineer')
        location = search_request.get('location', 'Remote')
        company_name = search_request.get('company', '').lower()
        
        # Determine company
        if company_name and company_name in self.companies:
            company = self.companies[company_name]
        else:
            # Pick a random company if none specified
            company = random.choice(list(self.companies.values()))
        
        # Determine job category and level
        job_category = self._categorize_job_title(job_title)
        experience_level = self._determine_experience_level(job_title)
        
        # Generate realistic job details
        job_data = {
            "job_id": self._generate_job_id(company['name'], job_title),
            "title": job_title,
            "company": company['name'],
            "location": self._get_realistic_location(location, company),
            "date_posted": self._generate_post_date(),
            "job_url": self._generate_job_url(company, job_title),
            "company_website": company['career_page'],
            "source": self._determine_source(company['name']),
            "confidence_score": self._generate_confidence_score(),
            "verification_status": "pending",
            "description_preview": self._generate_description_preview(job_title, company['name']),
            "job_type": self._generate_job_type(),
            "salary_range": self._generate_salary_range(experience_level, location),
            "company_info": {
                "industry": company['industries'],
                "size": company['company_size'],
                "domains": company['domains']
            }
        }
        
        return job_data
    
    def _categorize_job_title(self, title: str) -> str:
        """Categorize job title into main categories"""
        title_lower = title.lower()
        
        if any(word in title_lower for word in ['engineer', 'developer', 'programmer']):
            return 'engineering'
        elif any(word in title_lower for word in ['data', 'analyst', 'scientist']):
            return 'data'
        elif any(word in title_lower for word in ['product', 'manager', 'owner']):
            return 'product'
        elif any(word in title_lower for word in ['design', 'designer', 'ux', 'ui']):
            return 'design'
        elif any(word in title_lower for word in ['marketing', 'growth', 'brand']):
            return 'marketing'
        elif any(word in title_lower for word in ['sales', 'account', 'business']):
            return 'sales'
        else:
            return 'engineering'  # Default
    
    def _determine_experience_level(self, title: str) -> str:
        """Determine experience level from job title"""
        title_lower = title.lower()
        
        if any(word in title_lower for word in ['senior', 'sr', 'lead', 'principal']):
            return 'senior'
        elif any(word in title_lower for word in ['junior', 'jr', 'entry', 'associate']):
            return 'entry'
        elif any(word in title_lower for word in ['director', 'vp', 'head', 'chief']):
            return 'executive'
        else:
            return 'mid'  # Default
    
    def _get_realistic_location(self, requested_location: str, company: Dict) -> str:
        """Get a realistic location based on company and request"""
        if requested_location.lower() == 'remote':
            return 'Remote'
        
        # If specific location requested, use it
        if requested_location:
            return requested_location
        
        # Otherwise pick from company's typical locations
        return random.choice(company['locations'])
    
    def _generate_post_date(self) -> str:
        """Generate a realistic posting date (within last 30 days)"""
        days_ago = random.randint(0, 30)
        post_date = datetime.now() - timedelta(days=days_ago)
        return post_date.strftime("%Y-%m-%d")
    
    def _generate_job_url(self, company: Dict, job_title: str) -> str:
        """Generate a realistic job URL"""
        company_name = company['name'].lower()
        
        if company_name == 'amazon':
            return f"https://www.amazon.jobs/en/jobs/{random.randint(100000000, 999999999)}"
        elif company_name == 'google':
            return f"https://careers.google.com/jobs/results/{random.randint(100000000, 999999999)}"
        elif company_name == 'microsoft':
            return f"https://careers.microsoft.com/us/en/job/{random.randint(100000000, 999999999)}"
        elif company_name == 'apple':
            return f"https://jobs.apple.com/en-us/details/{random.randint(100000000, 999999999)}"
        elif company_name == 'meta':
            return f"https://careers.meta.com/jobs/{random.randint(100000000, 999999999)}"
        elif company_name == 'netflix':
            return f"https://jobs.netflix.com/jobs/{random.randint(100000000, 999999999)}"
        elif company_name == 'uber':
            return f"https://www.uber.com/careers/job/{random.randint(100000000, 999999999)}"
        elif company_name == 'airbnb':
            return f"https://careers.airbnb.com/positions/{random.randint(100000000, 999999999)}"
        elif company_name == 'stripe':
            return f"https://stripe.com/jobs/{random.randint(100000000, 999999999)}"
        elif company_name == 'snowflake':
            return f"https://careers.snowflake.com/jobs/{random.randint(100000000, 999999999)}"
        else:
            # Generic LinkedIn-style URL
            return f"https://www.linkedin.com/jobs/view/{random.randint(100000000, 999999999)}"
    
    def _determine_source(self, company_name: str) -> str:
        """Determine the source of the job posting"""
        # Some companies primarily use their own career sites
        direct_career_companies = ['amazon', 'google', 'microsoft', 'apple', 'meta', 'netflix']
        
        if company_name.lower() in direct_career_companies:
            return random.choice(['company_career', 'linkedin', 'indeed'])
        else:
            return random.choice(['linkedin', 'indeed', 'company_career'])
    
    def _generate_confidence_score(self) -> int:
        """Generate a realistic confidence score"""
        # Most jobs should have high confidence scores
        weights = [0.1, 0.2, 0.4, 0.2, 0.1]  # 70-90 range is most common
        ranges = [(60, 69), (70, 79), (80, 89), (90, 95), (96, 100)]
        
        chosen_range = random.choices(ranges, weights=weights)[0]
        return random.randint(chosen_range[0], chosen_range[1])
    
    def _generate_description_preview(self, job_title: str, company_name: str) -> str:
        """Generate a realistic job description preview"""
        templates = [
            f"Join {company_name} as a {job_title} and help us build the future. We're looking for talented individuals who are passionate about innovation and excellence.",
            f"{company_name} is seeking a {job_title} to join our growing team. You'll work on cutting-edge projects and collaborate with world-class engineers.",
            f"As a {job_title} at {company_name}, you'll have the opportunity to make a significant impact on our products and services. We value creativity, collaboration, and continuous learning.",
            f"{company_name} is hiring a {job_title} to help us scale our platform and deliver exceptional user experiences. Join us in our mission to transform the industry."
        ]
        
        return random.choice(templates)
    
    def _generate_job_type(self) -> str:
        """Generate a realistic job type"""
        types = ["Full-time", "Full-time", "Full-time", "Contract", "Part-time"]  # Full-time is most common
        return random.choice(types)
    
    def _generate_salary_range(self, experience_level: str, location: str) -> str:
        """Generate a realistic salary range based on experience and location"""
        # Determine location category
        if 'bay area' in location.lower() or 'san francisco' in location.lower() or 'mountain view' in location.lower():
            loc_category = 'bay_area'
        elif 'new york' in location.lower() or 'nyc' in location.lower():
            loc_category = 'nyc'
        elif 'seattle' in location.lower() or 'redmond' in location.lower():
            loc_category = 'seattle'
        elif 'austin' in location.lower():
            loc_category = 'austin'
        elif 'remote' in location.lower():
            loc_category = 'remote'
        else:
            loc_category = 'other'
        
        return self.salary_ranges[experience_level][loc_category]
    
    def _generate_job_id(self, company_name: str, job_title: str) -> str:
        """Generate a unique job ID"""
        import hashlib
        unique_string = f"{company_name}_{job_title}_{random.randint(1000, 9999)}"
        return hashlib.md5(unique_string.encode()).hexdigest()[:16] 