#!/usr/bin/env python3
"""
Test script for dashboard functionality
"""
import requests
import json

def test_dashboard():
    """Test the dashboard endpoints"""
    
    # 1. Create a trial user
    print("1. Creating trial user...")
    signup_response = requests.post(
        "http://localhost:8000/auth/trial-signup",
        json={"email": "dashboard@test.com", "password": "test123"}
    )
    
    if signup_response.status_code != 200:
        print(f"Signup failed: {signup_response.text}")
        return
    
    signup_data = signup_response.json()
    token = signup_data['token']
    print(f"✅ Trial user created with {signup_data['validations_remaining']} validations remaining")
    
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }
    
    # 2. Validate a job
    print("\n2. Validating a job...")
    validation_response = requests.post(
        "http://localhost:8000/validate-job",
        json={"job_url": "https://www.indeed.com/jobs?q=software+engineer"},
        headers=headers
    )
    
    if validation_response.status_code == 200:
        validation_data = validation_response.json()
        print(f"✅ Job validated - Ghost Score: {validation_data.get('ghostScore')}")
    else:
        print(f"❌ Validation failed: {validation_response.text}")
    
    # 3. Check validations endpoint
    print("\n3. Fetching validations...")
    validations_response = requests.get(
        "http://localhost:8000/validations",
        headers=headers
    )
    
    if validations_response.status_code == 200:
        validations_data = validations_response.json()
        print(f"✅ Found {len(validations_data['validations'])} validations")
        for val in validations_data['validations']:
            print(f"   - {val['job_title']} at {val['company']} (Score: {val['ghost_score']})")
    else:
        print(f"❌ Failed to fetch validations: {validations_response.text}")
    
    # 4. Check applications endpoint
    print("\n4. Fetching applications...")
    applications_response = requests.get(
        "http://localhost:8000/applications",
        headers=headers
    )
    
    if applications_response.status_code == 200:
        applications_data = applications_response.json()
        print(f"✅ Found {len(applications_data['applications'])} applications")
    else:
        print(f"❌ Failed to fetch applications: {applications_response.text}")

if __name__ == "__main__":
    test_dashboard() 