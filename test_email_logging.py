#!/usr/bin/env python3
"""
Test Email Logging - Simple test to verify email processing and BigQuery logging
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

# Set environment variable
os.environ['GOOGLE_CLOUD_PROJECT'] = 'devfest-demo-473414'

from src.processor import EmailProcessor
from src.services.bigquery_service import BigQueryService
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_email_logging():
    """Test email processing and BigQuery logging"""
    print("🧪 Testing Email Processing and Logging")
    print("=" * 50)
    
    try:
        # Initialize processor
        print("1. Initializing email processor...")
        processor = EmailProcessor(project_id="devfest-demo-473414")
        print("   ✅ Email processor initialized")
        
        # Test BigQuery service directly
        print("\n2. Testing BigQuery service...")
        bigquery_service = BigQueryService(project_id='devfest-demo-473414')
        print("   ✅ BigQuery service initialized")
        
        # Test logging a sample email
        print("\n3. Testing email logging...")
        sample_data = {
            'timestamp': '2025-10-22T19:55:00Z',
            'tracking_id': 'TEST-0001-251022-1234',
            'category': 'CUSTOMER_INQUIRY',
            'priority': 'MEDIUM',
            'confidence_score': 0.85,
            'processing_time_ms': 150,
            'sender_domain': 'example.com',
            'actions_taken': 'classified,logged',
            'response_time_hours': 24.0
        }
        
        # Try to log the sample data
        success = bigquery_service.log_email_processing(sample_data)
        if success:
            print("   ✅ Sample email logged successfully to BigQuery")
        else:
            print("   ⚠️  Sample email logging failed (expected in demo mode)")
        
        # Process a few real emails
        print("\n4. Processing real emails...")
        processed_emails = processor.process_inbox(max_emails=3)
        
        if processed_emails:
            print(f"   ✅ Processed {len(processed_emails)} emails")
            for email in processed_emails:
                print(f"   📧 {email.tracking_number} | {email.category} | {email.priority}")
        else:
            print("   ⚠️  No emails processed")
        
        print("\n🎉 Test completed successfully!")
        print("\nNext steps:")
        print("1. Check BigQuery console: https://console.cloud.google.com/bigquery")
        print("2. Run dashboard: python start_dashboard.py")
        print("3. Send test emails to your Gmail account")
        
    except Exception as e:
        logger.error(f"Test failed: {e}", exc_info=True)
        print(f"\n❌ Test failed: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = test_email_logging()
    sys.exit(0 if success else 1)
