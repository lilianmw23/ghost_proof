#!/usr/bin/env python3
"""
Test script to demonstrate enhanced company extraction from job descriptions
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.custom_ai_model import CustomAIModel

def test_company_extraction():
    """Test the company extraction functionality"""
    
    # Initialize the custom AI model
    ai_model = CustomAIModel()
    
    # Test cases with different company mention patterns
    test_cases = [
        {
            "title": "Senior Quality Engineer, Core Product",
            "description": "Kajabi is the leading creator commerce platform headquartered in Newport Beach, CA. We are looking for a talented engineer to join our team.",
            "expected": "Kajabi"
        },
        {
            "title": "Software Engineer",
            "description": "Join Microsoft and work on cutting-edge technologies. We are seeking experienced developers.",
            "expected": "Microsoft"
        },
        {
            "title": "Product Manager",
            "description": "About us: Google is a technology company that specializes in Internet-related services and products.",
            "expected": "Google"
        },
        {
            "title": "Data Scientist",
            "description": "We are a fast-growing startup called TechCorp Inc. looking for talented data scientists.",
            "expected": "TechCorp"
        },
        {
            "title": "Frontend Developer",
            "description": "Work with Apple to build amazing user experiences. We are looking for skilled developers.",
            "expected": "Apple"
        },
        {
            "title": "DevOps Engineer",
            "description": "Amazon Web Services is seeking a DevOps engineer to join our cloud infrastructure team.",
            "expected": "Amazon Web Services"
        }
    ]
    
    print("🧪 Testing Enhanced Company Extraction")
    print("=" * 50)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\nTest Case {i}:")
        print(f"Title: {test_case['title']}")
        print(f"Description: {test_case['description'][:100]}...")
        
        # Extract company name
        extracted_company = ai_model.extract_company_from_description(
            test_case['description'], 
            test_case['title']
        )
        
        print(f"Expected: {test_case['expected']}")
        print(f"Extracted: {extracted_company}")
        
        # Check if extraction was successful
        if extracted_company.lower() in test_case['expected'].lower() or test_case['expected'].lower() in extracted_company.lower():
            print("✅ PASS")
        else:
            print("❌ FAIL")
    
    print("\n" + "=" * 50)
    print("🎯 Enhanced Company Extraction Test Complete!")

if __name__ == "__main__":
    test_company_extraction() 