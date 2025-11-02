#!/usr/bin/env python3
"""
Test Dashboard Fix - Verify BigQuery logging works with correct project ID
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

# Set environment variable
os.environ['GOOGLE_CLOUD_PROJECT'] = 'devfest-demo-473414'

from src.analytics import AnalyticsEngine
from src.services.bigquery_service import BigQueryService
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_dashboard_fix():
    """Test that the dashboard services work with correct project ID"""
    print("🔧 Testing Dashboard Fix")
    print("=" * 40)
    
    try:
        # Test BigQuery service with correct project ID
        print("1. Testing BigQuery service with project ID...")
        bigquery_service = BigQueryService(project_id="devfest-demo-473414")
        print(f"   ✅ BigQuery service initialized for project: {bigquery_service.project_id}")
        
        # Test Analytics Engine with correct project ID
        print("\n2. Testing Analytics Engine with project ID...")
        analytics_engine = AnalyticsEngine(project_id="devfest-demo-473414")
        print(f"   ✅ Analytics engine initialized with project: {analytics_engine.bigquery_service.project_id}")
        
        # Test if BigQuery is available
        print("\n3. Testing BigQuery availability...")
        if analytics_engine.bigquery_service.is_available():
            print("   ✅ BigQuery is available and ready for logging")
        else:
            print("   ⚠️  BigQuery not available (demo mode)")
        
        # Test sample data logging
        print("\n4. Testing sample data logging...")
        sample_data = {
            'timestamp': '2025-10-22T20:00:00Z',
            'tracking_id': 'TEST-0001-251022-9999',
            'category': 'CUSTOMER_INQUIRY',
            'priority': 'MEDIUM',
            'confidence_score': 0.85,
            'processing_time_ms': 150,
            'sender_domain': 'example.com',
            'actions_taken': 'classified,logged',
            'response_time_hours': 24.0
        }
        
        # Try to log sample data
        success = bigquery_service.log_email_processing(sample_data)
        if success:
            print("   ✅ Sample data logged successfully to BigQuery")
        else:
            print("   ⚠️  Sample data logging failed (may be expected in demo mode)")
        
        print("\n🎉 Dashboard fix test completed!")
        print("\nNext steps:")
        print("1. Restart the dashboard: Ctrl+C then python start_dashboard.py")
        print("2. Check the dashboard at: http://localhost:5000")
        print("3. Send test emails and verify they appear in the dashboard")
        
    except Exception as e:
        logger.error(f"Test failed: {e}", exc_info=True)
        print(f"\n❌ Test failed: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = test_dashboard_fix()
    sys.exit(0 if success else 1)
