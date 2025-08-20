#!/usr/bin/env python3
"""
Test script for location extraction from job URLs
"""
import requests
import json

def test_location_extraction():
    """Test location extraction from various job URLs"""
    urls = [
        "https://www.linkedin.com/jobs/view/123456789",
        "https://www.indeed.com/viewjob?jk=abc123",
        "https://www.ziprecruiter.com/job/xyz789"
    ]
    
    for url in urls:
        try:
            response = requests.post(
                "http://localhost:8000/validate-job",
                json={"job_url": url},
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"\nURL: {url}")
                print(f"Job Title: {result.get('jobTitle', 'Unknown')}")
                print(f"Company: {result.get('company', 'Unknown')}")
                print(f"Location: {result.get('location', 'Unknown')}")
                print(f"Ghost Score: {result.get('ghostScore', 0)}")
            else:
                print(f"Error for {url}: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"Error testing {url}: {e}")

if __name__ == "__main__":
    test_location_extraction() 