import os
import json
import asyncio
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import re # Added for extract_company_from_description

# Try to import ML dependencies, but make them optional
try:
    import numpy as np
    import pandas as pd
    from sklearn.model_selection import train_test_split
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import classification_report, accuracy_score
    import joblib
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False
    print("Warning: scikit-learn not available")

try:
    import torch
    import torch.nn as nn
    from torch.utils.data import Dataset
    from transformers import AutoTokenizer, AutoModel, TrainingArguments, Trainer
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    print("Warning: transformers not available")

try:
    import requests
    from bs4 import BeautifulSoup
    from playwright.async_api import async_playwright
    SCRAPING_AVAILABLE = True
except ImportError:
    SCRAPING_AVAILABLE = False
    print("Warning: scraping dependencies not available")

class JobPostingDataset(Dataset):
    """Custom dataset for job posting data"""
    def __init__(self, texts, labels, tokenizer, max_length=512):
        self.texts = texts
        self.labels = labels
        self.tokenizer = tokenizer
        self.max_length = max_length
    
    def __len__(self):
        return len(self.texts)
    
    def __getitem__(self, idx):
        text = str(self.texts[idx])
        label = self.labels[idx]
        
        encoding = self.tokenizer(
            text,
            truncation=True,
            padding='max_length',
            max_length=self.max_length,
            return_tensors='pt'
        )
        
        return {
            'input_ids': encoding['input_ids'].flatten(),
            'attention_mask': encoding['attention_mask'].flatten(),
            'labels': torch.tensor(label, dtype=torch.long)
        }

class GhostJobClassifier(nn.Module):
    """Custom neural network for ghost job classification"""
    def __init__(self, model_name="bert-base-uncased", num_classes=2):
        super(GhostJobClassifier, self).__init__()
        self.bert = AutoModel.from_pretrained(model_name)
        self.dropout = nn.Dropout(0.3)
        self.classifier = nn.Linear(self.bert.config.hidden_size, num_classes)
        
    def forward(self, input_ids, attention_mask):
        outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        pooled_output = outputs.pooler_output
        pooled_output = self.dropout(pooled_output)
        logits = self.classifier(pooled_output)
        return logits

class CustomAIModel:
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.vectorizer = None
        self.classifier = None
        self.model_path = "models/ghost_job_classifier"
        self.data_path = "data/job_postings"
        
        # Create directories if they don't exist
        os.makedirs(self.model_path, exist_ok=True)
        os.makedirs(self.data_path, exist_ok=True)
        
        # Check if dependencies are available
        self.ml_available = ML_AVAILABLE
        self.transformers_available = TRANSFORMERS_AVAILABLE
        self.scraping_available = SCRAPING_AVAILABLE
        
    async def collect_training_data(self, platforms: List[str] = None) -> Optional['pd.DataFrame']:
        """
        Collect job posting data from multiple platforms
        """
        if not self.scraping_available:
            print("Scraping not available - skipping data collection")
            return None
            
        if platforms is None:
            platforms = [
                'linkedin', 'indeed', 'glassdoor', 'careerbuilder', 
                'ziprecruiter', 'monster', 'simplyhired', 'lensa'
            ]
        
        all_data = []
        
        for platform in platforms:
            print(f"Collecting data from {platform}...")
            platform_data = await self._scrape_platform(platform)
            all_data.extend(platform_data)
        
        if not all_data:
            print("No data collected")
            return None
        
        # Convert to DataFrame
        if self.ml_available:
            import pandas as pd
            df = pd.DataFrame(all_data)
            
            # Save raw data
            df.to_csv(f"{self.data_path}/raw_job_data_{datetime.now().strftime('%Y%m%d')}.csv", index=False)
            
            return df
        else:
            print("Pandas not available - returning None")
            return None
    
    async def _scrape_platform(self, platform: str) -> List[Dict]:
        """Scrape job postings from a specific platform"""
        data = []
        
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                
                # Platform-specific scraping logic
                if platform == 'linkedin':
                    data = await self._scrape_linkedin(page)
                elif platform == 'indeed':
                    data = await self._scrape_indeed(page)
                elif platform == 'glassdoor':
                    data = await self._scrape_glassdoor(page)
                # Add more platforms...
                
                await browser.close()
                
        except Exception as e:
            print(f"Error scraping {platform}: {e}")
        
        return data
    
    async def _scrape_linkedin(self, page) -> List[Dict]:
        """
        Scrape LinkedIn job postings
        """
        try:
            # Wait for content to load
            await page.wait_for_load_state("networkidle")
            
            # Extract job details
            job_data = []
            
            # Try multiple selectors for title
            title_selectors = [
                'h1',
                '[data-test-id="job-details-title"]',
                '.job-details-title',
                '.job-title'
            ]
            
            title = "Unknown Title"
            for selector in title_selectors:
                try:
                    element = page.locator(selector).first
                    if await element.count() > 0:
                        title = await element.text_content() or "Unknown Title"
                        break
                except:
                    continue
            
            # Try multiple selectors for company
            company_selectors = [
                '[data-test-id="job-details-company-name"]',
                '.job-details-company',
                '.company-name',
                '[data-test-id="company-name"]'
            ]
            
            company = "Unknown Company"
            for selector in company_selectors:
                try:
                    element = page.locator(selector).first
                    if await element.count() > 0:
                        company = await element.text_content() or "Unknown Company"
                        break
                except:
                    continue
            
            # Try to extract location
            location_selectors = [
                '[data-test-id="job-details-location"]',
                '.job-details-location',
                '.location',
                '[data-test-id="location"]'
            ]
            
            location = "Unknown Location"
            for selector in location_selectors:
                try:
                    element = page.locator(selector).first
                    if await element.count() > 0:
                        location = await element.text_content() or "Unknown Location"
                        break
                except:
                    continue
            
            # Try multiple selectors for description
            description_selectors = [
                '[data-test-id="job-details-description"]',
                '.job-description',
                '.description',
                '[data-test-id="description"]'
            ]
            
            description = ""
            for selector in description_selectors:
                try:
                    element = page.locator(selector).first
                    if await element.count() > 0:
                        description = await element.text_content() or ""
                        break
                except:
                    continue
            
            # Extract applicant count
            applicant_count = None
            try:
                applicant_element = page.locator('[data-test-id="applicant-count"]').first
                if await applicant_element.count() > 0:
                    applicant_text = await applicant_element.text_content() or ""
                    applicant_count = self._extract_applicant_count(applicant_text)
            except:
                pass
            
            # Check for "See who was hired" indicator
            has_hired_indicator = await page.locator('text="See who was hired"').count() > 0
            
            # Check if job is expired
            is_expired = await page.locator('text="No longer accepting applications"').count() > 0
            
            job_data.append({
                "title": title.strip(),
                "company": company.strip(),
                "location": location.strip(),
                "description": description.strip(),
                "applicant_count": applicant_count,
                "has_hired_indicator": has_hired_indicator,
                "is_expired": is_expired,
                "platform": "linkedin"
            })
            
            return job_data
        except Exception as e:
            print(f"Error scraping LinkedIn: {e}")
            return []
    
    async def _scrape_indeed(self, page) -> List[Dict]:
        """
        Scrape Indeed job postings
        """
        try:
            await page.wait_for_load_state("networkidle")
            
            # Extract job details
            title = await page.locator('h1').first.text_content() or "Unknown Title"
            company = await page.locator('[data-testid="jobsearch-CompanyInfoContainer"]').text_content() or "Unknown Company"
            description = await page.locator('[data-testid="jobsearch-JobComponent-description"]').text_content() or ""
            
            # Try to extract location
            location_selectors = [
                '[data-testid="jobsearch-Location"]',
                '.jobsearch-Location',
                '.location'
            ]
            
            location = "Unknown Location"
            for selector in location_selectors:
                try:
                    element = page.locator(selector).first
                    if await element.count() > 0:
                        location = await element.text_content() or "Unknown Location"
                        break
                except:
                    continue
            
            return [{
                "title": title.strip(),
                "company": company.strip(),
                "location": location.strip(),
                "description": description.strip(),
                "platform": "indeed"
            }]
        except Exception as e:
            print(f"Error scraping Indeed: {e}")
            return []
    
    async def _scrape_glassdoor(self, page) -> List[Dict]:
        """
        Scrape Glassdoor job postings
        """
        try:
            await page.wait_for_load_state("networkidle")
            
            title = await page.locator('h1').first.text_content() or "Unknown Title"
            company = await page.locator('.employer-name').text_content() or "Unknown Company"
            description = await page.locator('.job-description').text_content() or ""
            
            # Try to extract location
            location_selectors = [
                '.location',
                '.job-location',
                '[data-testid="location"]'
            ]
            
            location = "Unknown Location"
            for selector in location_selectors:
                try:
                    element = page.locator(selector).first
                    if await element.count() > 0:
                        location = await element.text_content() or "Unknown Location"
                        break
                except:
                    continue
            
            return [{
                "title": title.strip(),
                "company": company.strip(),
                "location": location.strip(),
                "description": description.strip(),
                "platform": "glassdoor"
            }]
        except Exception as e:
            print(f"Error scraping Glassdoor: {e}")
            return []
    
    def label_data(self, df: 'pd.DataFrame') -> 'pd.DataFrame':
        """
        Label the collected data using heuristics
        """
        if not self.ml_available:
            print("ML libraries not available - skipping labeling")
            return None
            
        import pandas as pd
        
        # Add ghost job labels based on heuristics
        df['is_ghost'] = False
        
        # Heuristic 1: Jobs with "See who was hired" indicator
        df.loc[df['has_hired_indicator'] == True, 'is_ghost'] = True
        
        # Heuristic 2: Jobs with high applicant count (>100)
        df.loc[df['applicant_count'] > 100, 'is_ghost'] = True
        
        # Heuristic 3: Jobs not found on company career page
        df.loc[df['company_match'] == False, 'is_ghost'] = True
        
        # Heuristic 4: Jobs with suspicious keywords
        suspicious_keywords = ['urgent', 'immediate', 'quick', 'fast', 'easy', 'work from home', 'remote']
        for keyword in suspicious_keywords:
            mask = df['title'].str.contains(keyword, case=False, na=False) | \
                   df['description'].str.contains(keyword, case=False, na=False)
            df.loc[mask, 'is_ghost'] = True
        
        # Heuristic 5: Very short descriptions
        df.loc[df['description'].str.len() < 100, 'is_ghost'] = True
        
        return df
    
    def prepare_features(self, df: 'pd.DataFrame') -> Tuple[Optional['np.ndarray'], Optional['np.ndarray']]:
        """
        Prepare features for training
        """
        if not self.ml_available:
            print("ML libraries not available - skipping feature preparation")
            return None, None
            
        import pandas as pd
        import numpy as np
        from sklearn.feature_extraction.text import TfidfVectorizer
        
        # Prepare text features
        text_features = df['title'] + ' ' + df['description'].fillna('')
        
        # TF-IDF vectorization
        vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        X_text = vectorizer.fit_transform(text_features)
        
        # Prepare numerical features
        numerical_features = df[['applicant_count', 'has_hired_indicator', 'company_match']].fillna(0)
        X_numerical = numerical_features.values
        
        # Combine features
        X = np.hstack([X_text.toarray(), X_numerical])
        y = df['is_ghost'].values
        
        return X, y
    
    def train_classical_model(self, X: np.ndarray, y: np.ndarray):
        """Train a classical ML model (Random Forest)"""
        if not self.ml_available or X is None or y is None:
            print("ML dependencies not available - skipping classical model training")
            return
            
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        self.classifier = RandomForestClassifier(n_estimators=100, random_state=42)
        self.classifier.fit(X_train, y_train)
        
        # Evaluate
        y_pred = self.classifier.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        print(f"Random Forest Accuracy: {accuracy:.3f}")
        print(classification_report(y_test, y_pred))
        
        # Save model
        joblib.dump(self.classifier, f"{self.model_path}/random_forest_model.pkl")
        joblib.dump(self.vectorizer, f"{self.model_path}/tfidf_vectorizer.pkl")
    
    def train_transformer_model(self, df: 'pd.DataFrame'):
        """
        Train BERT-based transformer model
        """
        if not self.transformers_available:
            print("Transformers not available - skipping transformer training")
            return
            
        import pandas as pd
        import torch
        from transformers import AutoTokenizer, AutoModelForSequenceClassification, TrainingArguments, Trainer
        from sklearn.model_selection import train_test_split
        
        # Prepare data
        texts = df['title'] + ' ' + df['description'].fillna('')
        labels = df['is_ghost'].astype(int).values
        
        # Split data
        train_texts, val_texts, train_labels, val_labels = train_test_split(
            texts, labels, test_size=0.2, random_state=42
        )
        
        # Load tokenizer and model
        tokenizer = AutoTokenizer.from_pretrained('bert-base-uncased')
        model = AutoModelForSequenceClassification.from_pretrained(
            'bert-base-uncased', num_labels=2
        )
        
        # Tokenize data
        train_encodings = tokenizer(train_texts.tolist(), truncation=True, padding=True)
        val_encodings = tokenizer(val_texts.tolist(), truncation=True, padding=True)
        
        # Create datasets
        train_dataset = JobPostingDataset(train_encodings, train_labels)
        val_dataset = JobPostingDataset(val_encodings, val_labels)
        
        # Training arguments
        training_args = TrainingArguments(
            output_dir=f"{self.model_path}/bert_model",
            num_train_epochs=3,
            per_device_train_batch_size=8,
            per_device_eval_batch_size=8,
            warmup_steps=500,
            weight_decay=0.01,
            logging_dir=f"{self.model_path}/logs",
            logging_steps=10,
        )
        
        # Train model
        trainer = Trainer(
            model=model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=val_dataset
        )
        
        trainer.train()
        
        # Save model
        model.save_pretrained(f"{self.model_path}/bert_model")
        tokenizer.save_pretrained(f"{self.model_path}/bert_model")
    
    def predict(self, job_data: Dict) -> Dict:
        """Predict if a job posting is a ghost job"""
        # Enhanced company extraction from description
        company = job_data.get('company', 'Unknown Company')
        description = job_data.get('description', '')
        title = job_data.get('title', '')
        
        # If company is unknown, try to extract from description
        if company == "Unknown Company" and description:
            company = self.extract_company_from_description(description, title)
            # Update the job_data with the extracted company
            job_data['company'] = company
        
        # Combine text features
        text_features = f"{job_data.get('title', '')} {company} {job_data.get('description', '')}"
        
        # Use classical model if available
        if self.classifier and self.vectorizer and self.ml_available:
            try:
                X = self.vectorizer.transform([text_features])
                rf_prediction = self.classifier.predict_proba(X)[0]
                rf_confidence = max(rf_prediction)
                rf_is_ghost = 1 if rf_prediction[1] > 0.5 else 0
            except Exception as e:
                print(f"Random Forest prediction failed: {e}")
                rf_prediction = None
                rf_confidence = 0
                rf_is_ghost = 0
        else:
            rf_prediction = None
            rf_confidence = 0
            rf_is_ghost = 0
        
        # Use transformer model if available
        if self.model and self.tokenizer and self.transformers_available:
            try:
                inputs = self.tokenizer(
                    text_features,
                    truncation=True,
                    padding=True,
                    return_tensors="pt"
                )
                
                with torch.no_grad():
                    outputs = self.model(**inputs)
                    probabilities = torch.softmax(outputs, dim=1)
                    bert_prediction = probabilities.numpy()[0]
                    bert_confidence = max(bert_prediction)
                    bert_is_ghost = 1 if bert_prediction[1] > 0.5 else 0
            except Exception as e:
                print(f"BERT prediction failed: {e}")
                bert_prediction = None
                bert_confidence = 0
                bert_is_ghost = 0
        else:
            bert_prediction = None
            bert_confidence = 0
            bert_is_ghost = 0
        
        # Combine predictions (ensemble)
        if rf_prediction is not None and bert_prediction is not None:
            ensemble_prediction = (rf_prediction + bert_prediction) / 2
            ensemble_confidence = max(ensemble_prediction)
            ensemble_is_ghost = 1 if ensemble_prediction[1] > 0.5 else 0
        else:
            ensemble_prediction = rf_prediction if rf_prediction is not None else bert_prediction
            ensemble_confidence = rf_confidence if rf_confidence > 0 else bert_confidence
            ensemble_is_ghost = rf_is_ghost if rf_prediction is not None else bert_is_ghost
        
        return {
            'is_ghost': bool(ensemble_is_ghost),
            'confidence': float(ensemble_confidence),
            'extracted_company': company,  # Include the extracted company name
            'rf_prediction': rf_prediction.tolist() if rf_prediction is not None else None,
            'bert_prediction': bert_prediction.tolist() if bert_prediction is not None else None,
            'ensemble_prediction': ensemble_prediction.tolist() if ensemble_prediction is not None else None
        }
    
    async def analyze_job(self, job_info: Dict, company_match: Dict, linkedin_analysis: Dict, logo_validation: Dict) -> Dict:
        """
        Analyze a job posting using all available data sources
        """
        try:
            # Prepare job data for prediction
            job_data = {
                'title': job_info.get('title', ''),
                'company': job_info.get('company', ''),
                'description': job_info.get('description', ''),
                'location': job_info.get('location', ''),
                'url': job_info.get('url', '')
            }
            
            # Get base prediction
            base_prediction = self.predict(job_data)
            
            # Enhance prediction with additional context
            enhanced_analysis = {
                'prediction': base_prediction,
                'context_analysis': {
                    'company_verification': company_match.get('found', False),
                    'linkedin_indicators': {
                        'applicant_count': linkedin_analysis.get('applicant_count'),
                        'has_hired_indicator': linkedin_analysis.get('has_hired_indicator'),
                        'is_expired': linkedin_analysis.get('is_expired', False)
                    },
                    'logo_validation': {
                        'logo_extracted': logo_validation.get('logo_extracted', False),
                        'company_verified': logo_validation.get('company_verified', False),
                        'position_verified': logo_validation.get('position_verified', False),
                        'overall_confidence': logo_validation.get('overall_confidence', 0.0)
                    }
                },
                'risk_factors': [],
                'confidence_boost': 0.0
            }
            
            # Analyze risk factors
            if not company_match.get('found', False):
                enhanced_analysis['risk_factors'].append('Company not found on career page')
                enhanced_analysis['confidence_boost'] -= 0.1
            
            if linkedin_analysis.get('is_expired', False):
                enhanced_analysis['risk_factors'].append('Job posting appears expired')
                enhanced_analysis['confidence_boost'] -= 0.15
            
            if logo_validation.get('logo_extracted', False) and logo_validation.get('position_verified', False):
                enhanced_analysis['risk_factors'].append('Position verified on company career page')
                enhanced_analysis['confidence_boost'] += 0.2
            
            if linkedin_analysis.get('applicant_count', 0) > 0:
                enhanced_analysis['risk_factors'].append('Active applicants detected')
                enhanced_analysis['confidence_boost'] += 0.1
            
            # Adjust final confidence
            final_confidence = base_prediction['confidence'] + enhanced_analysis['confidence_boost']
            final_confidence = max(0.0, min(1.0, final_confidence))
            
            enhanced_analysis['final_confidence'] = final_confidence
            enhanced_analysis['final_prediction'] = final_confidence > 0.5
            
            return enhanced_analysis
            
        except Exception as e:
            print(f"Error in enhanced job analysis: {e}")
            return {
                'prediction': {'is_ghost': True, 'confidence': 0.5, 'extracted_company': 'Unknown'},
                'context_analysis': {},
                'risk_factors': ['Analysis failed'],
                'confidence_boost': 0.0,
                'final_confidence': 0.5,
                'final_prediction': True
            }
    
    def load_models(self):
        """Load trained models"""
        try:
            # Load classical model
            if os.path.exists(f"{self.model_path}/random_forest_model.pkl") and self.ml_available:
                self.classifier = joblib.load(f"{self.model_path}/random_forest_model.pkl")
                self.vectorizer = joblib.load(f"{self.model_path}/tfidf_vectorizer.pkl")
                print("Loaded Random Forest model")
            
            # Load transformer model
            if os.path.exists(f"{self.model_path}/bert_model") and self.transformers_available:
                self.model = GhostJobClassifier.from_pretrained(f"{self.model_path}/bert_model")
                self.tokenizer = AutoTokenizer.from_pretrained(f"{self.model_path}/bert_model")
                print("Loaded BERT model")
                
        except Exception as e:
            print(f"Error loading models: {e}")
    
    async def train_full_pipeline(self):
        """Complete training pipeline"""
        print("Starting full training pipeline...")
        
        # 1. Collect data
        df = await self.collect_training_data()
        if df is None:
            print("No data collected - skipping training")
            return
            
        print(f"Collected {len(df)} job postings")
        
        # 2. Label data
        df = self.label_data(df)
        print(f"Labeled data: {df['is_ghost'].sum()} ghost jobs out of {len(df)} total")
        
        # 3. Prepare features
        X, y = self.prepare_features(df)
        if X is not None and y is not None:
            print(f"Prepared features: {X.shape}")
            
            # 4. Train classical model
            self.train_classical_model(X, y)
            
            # 5. Train transformer model
            self.train_transformer_model(df)
        else:
            print("Feature preparation failed - skipping model training")
        
        print("Training pipeline completed!") 

    def extract_company_from_description(self, description: str, title: str) -> str:
        """
        Extract company name from job description using various patterns
        """
        if not description:
            return "Unknown Company"
        
        # Common patterns for company mentions in job descriptions
        company_patterns = [
            r'(?:at|with|for|join|work at|work with|work for)\s+([A-Z][A-Za-z\s&.,]+?)(?:\s+is|\s+has|\s+offers|\s+provides|\s+seeks|\s+looking|\s+searching)',
            r'(?:company|organization|firm|startup|enterprise)\s+([A-Z][A-Za-z\s&.,]+?)(?:\s+is|\s+has|\s+offers|\s+provides|\s+seeks|\s+looking|\s+searching)',
            r'([A-Z][A-Za-z\s&.,]+?)\s+(?:is|has|offers|provides|seeks|looking|searching)\s+(?:a|an)\s+(?:position|role|opportunity)',
            r'(?:About|About us|Company|Organization)\s*:?\s*([A-Z][A-Za-z\s&.,]+?)(?:\s|\.|$)',
            r'(?:We are|We\'re|We are a|We\'re a)\s+([A-Z][A-Za-z\s&.,]+?)(?:\s+company|\s+organization|\s+firm|\s+startup)',
            r'([A-Z][A-Za-z\s&.,]+?)\s+(?:is|has|offers|provides|seeks|looking|searching)\s+(?:for|to|a|an)',
            r'(?:Join|Work with|Work for|Work at)\s+([A-Z][A-Za-z\s&.,]+?)(?:\s+and|\s+to|\s+as|\s+in|\s+on)',
            r'([A-Z][A-Za-z\s&.,]+?)\s+(?:is|has|offers|provides|seeks|looking|searching)\s+(?:for|to|a|an)\s+(?:talented|experienced|skilled|qualified)',
            # New patterns for better multi-word company detection
            r'([A-Z][A-Za-z\s&.,]+?)\s+(?:Web Services|Cloud|Technologies|Systems|Solutions|Services|Inc|Corp|LLC|Ltd)',
            r'(?:Amazon Web Services|Microsoft Azure|Google Cloud|IBM Cloud)\s+(?:is|has|offers|provides|seeks|looking|searching)',
            r'([A-Z][A-Za-z\s&.,]+?)\s+(?:is seeking|is looking for|is hiring|has an opening for)',
        ]
        
        # Look for company names in the description
        for pattern in company_patterns:
            matches = re.findall(pattern, description, re.IGNORECASE)
            for match in matches:
                company_name = match.strip()
                # Clean up the company name
                company_name = re.sub(r'[^\w\s&.,]', '', company_name).strip()
                if len(company_name) > 2 and company_name.lower() not in ['the', 'a', 'an', 'and', 'or', 'but']:
                    return company_name
        
        # Special handling for known multi-word companies
        known_companies = [
            'Amazon Web Services',
            'Microsoft Azure', 
            'Google Cloud',
            'IBM Cloud',
            'Oracle Cloud',
            'Salesforce',
            'Adobe Creative Cloud'
        ]
        
        for company in known_companies:
            if company.lower() in description.lower():
                return company
        
        # Look for common company indicators
        company_indicators = [
            r'([A-Z][A-Za-z\s&.,]+?)\s+(?:Inc|Corp|LLC|Ltd|Company|Organization|Enterprise|Group|Technologies|Systems|Solutions|Services)',
            r'(?:Inc|Corp|LLC|Ltd|Company|Organization|Enterprise|Group|Technologies|Systems|Solutions|Services)\s+([A-Z][A-Za-z\s&.,]+?)',
        ]
        
        for pattern in company_indicators:
            matches = re.findall(pattern, description, re.IGNORECASE)
            for match in matches:
                company_name = match.strip()
                if len(company_name) > 2:
                    return company_name
        
        # Look for capitalized words that might be company names
        # (words that start with capital letters and appear multiple times)
        words = re.findall(r'\b[A-Z][a-z]+\b', description)
        word_counts = {}
        for word in words:
            if len(word) > 2 and word.lower() not in ['the', 'and', 'for', 'are', 'you', 'will', 'can', 'have', 'with', 'this', 'that', 'from', 'your', 'team', 'work', 'role', 'job', 'position', 'company', 'organization']:
                word_counts[word] = word_counts.get(word, 0) + 1
        
        # Return the most frequently mentioned capitalized word as potential company name
        if word_counts:
            most_frequent = max(word_counts.items(), key=lambda x: x[1])
            if most_frequent[1] >= 2:  # Appears at least twice
                return most_frequent[0]
        
        return "Unknown Company" 