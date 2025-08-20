#!/usr/bin/env python3
"""
Training script for the custom Ghost Job Detection AI model
"""

import asyncio
import os
import sys
from datetime import datetime

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.custom_ai_model import CustomAIModel

async def main():
    """Main training function"""
    print("🚀 Starting Ghost Job Detection AI Model Training")
    print("=" * 60)
    
    # Initialize the custom AI model
    model = CustomAIModel()
    
    try:
        # Run the full training pipeline
        await model.train_full_pipeline()
        
        print("\n✅ Training completed successfully!")
        print(f"📁 Models saved to: {model.model_path}")
        print(f"📊 Data saved to: {model.data_path}")
        
        # Test the model with a sample
        print("\n🧪 Testing the model...")
        test_job = {
            'title': 'Software Engineer - Urgent Hiring',
            'company': 'TechCorp Inc',
            'description': 'We are urgently looking for a software engineer. No experience needed. Quick hiring process.'
        }
        
        prediction = model.predict(test_job)
        print(f"Test prediction: {prediction}")
        
    except Exception as e:
        print(f"❌ Training failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main()) 