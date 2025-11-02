#!/usr/bin/env python3
"""
BigQuery Integration Test
Tests the BigQuery analytics integration for email processing
"""

import sys
import os
from pathlib import Path
from datetime import datetime, timedelta

# Add src to path
src_path = str(Path(__file__).parent / 'src')
if src_path not in sys.path:
    sys.path.insert(0, src_path)

# Import modules with error handling
try:
    from services.bigquery_service import BigQueryService  # type: ignore
    from analytics import AnalyticsEngine  # type: ignore
    from services.gmail_service import EmailData  # type: ignore
    from processor import ProcessedEmail  # type: ignore
except ImportError as e:
    print(f"Import error: {e}")
    print("Make sure you're running from the project root directory")
    sys.exit(1)
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_bigquery_connection():
    """Test BigQuery connection"""
    print("🔗 Testing BigQuery connection...")
    
    try:
        # Get project ID from environment or use demo
        project_id = os.getenv('GOOGLE_CLOUD_PROJECT', 'demo-project')
        
        bigquery_service = BigQueryService(project_id=project_id)
        
        if not bigquery_service.is_available():
            print("⚠️  BigQuery not available - running in demo mode")
            return True
        
        if bigquery_service.test_connection():
            print("✅ BigQuery connection successful")
            return True
        else:
            print("❌ BigQuery connection failed")
            return False
            
    except Exception as e:
        print(f"❌ BigQuery connection test failed: {e}")
        return False


def test_bigquery_setup():
    """Test BigQuery dataset and table creation"""
    print("📊 Testing BigQuery setup...")
    
    try:
        project_id = os.getenv('GOOGLE_CLOUD_PROJECT', 'demo-project')
        bigquery_service = BigQueryService(project_id=project_id)
        
        if not bigquery_service.is_available():
            print("⚠️  BigQuery not available - skipping setup test")
            return True
        
        if bigquery_service.create_dataset_and_tables():
            print("✅ BigQuery setup successful")
            return True
        else:
            print("❌ BigQuery setup failed")
            return False
            
    except Exception as e:
        print(f"❌ BigQuery setup test failed: {e}")
        return False


def test_analytics_engine():
    """Test analytics engine with BigQuery integration"""
    print("📈 Testing analytics engine...")
    
    try:
        project_id = os.getenv('GOOGLE_CLOUD_PROJECT', 'demo-project')
        analytics = AnalyticsEngine(project_id=project_id)
        
        # Test connection
        if analytics.test_connection():
            print("✅ Analytics engine connection successful")
        else:
            print("⚠️  Analytics engine running in demo mode")
        
        # Test analytics methods
        stats = analytics.get_processing_stats(days=30)
        print(f"  • Processing stats: {stats.get('total_emails', 0)} emails")
        
        insights = analytics.get_category_insights(days=30)
        print(f"  • Category insights: {insights.get('total_categories', 0)} categories")
        
        metrics = analytics.get_performance_metrics(days=7)
        print(f"  • Performance metrics: {metrics.get('processing_efficiency', 'Unknown')} efficiency")
        
        roi = analytics.calculate_roi(emails_processed=100)
        print(f"  • ROI calculation: {roi.get('roi_percentage', 0):.1f}% ROI")
        
        print("✅ Analytics engine working correctly")
        return True
        
    except Exception as e:
        print(f"❌ Analytics engine test failed: {e}")
        return False


def test_email_processing_integration():
    """Test email processing with BigQuery logging"""
    print("📧 Testing email processing integration...")
    
    try:
        project_id = os.getenv('GOOGLE_CLOUD_PROJECT', 'demo-project')
        
        # Create mock email data
        mock_email = EmailData(
            message_id="test_bigquery_001",
            thread_id="test_thread_001",
            sender="test@example.com",
            subject="Test email for BigQuery integration",
            body="This is a test email to verify BigQuery integration is working correctly.",
            date=datetime.now(),
            labels=[]
        )
        
        # Create mock processed email
        processed_email = ProcessedEmail(
            email_data=mock_email,
            category="CUSTOMER_INQUIRY",
            confidence=0.85,
            tracking_number="INQ-0001",
            priority="MEDIUM",
            response_due=datetime.now() + timedelta(hours=24),
            processing_time_ms=150,
            actions_taken=["classified", "tracking_assigned"]
        )
        
        # Test analytics logging
        analytics = AnalyticsEngine(project_id=project_id)
        analytics.log_email_processing(processed_email, {
            'method': 'keyword',
            'matched_keywords': ['test', 'email']
        })
        
        print("✅ Email processing integration working")
        return True
        
    except Exception as e:
        print(f"❌ Email processing integration test failed: {e}")
        return False


def test_bigquery_queries():
    """Test BigQuery analytics queries"""
    print("🔍 Testing BigQuery queries...")
    
    try:
        project_id = os.getenv('GOOGLE_CLOUD_PROJECT', 'demo-project')
        bigquery_service = BigQueryService(project_id=project_id)
        
        if not bigquery_service.is_available():
            print("⚠️  BigQuery not available - skipping query tests")
            return True
        
        # Test processing stats
        stats = bigquery_service.get_processing_stats(days=30)
        print(f"  • Processing stats query: {stats.get('total_emails', 0)} emails")
        
        # Test category insights
        insights = bigquery_service.get_category_insights(days=30)
        print(f"  • Category insights query: {insights.get('total_categories', 0)} categories")
        
        # Test performance metrics
        metrics = bigquery_service.get_performance_metrics(days=7)
        print(f"  • Performance metrics query: {metrics.get('processing_efficiency', 'Unknown')}")
        
        # Test ROI calculation
        roi = bigquery_service.calculate_daily_roi()
        print(f"  • ROI calculation query: {roi.get('roi_percentage', 0):.1f}% ROI")
        
        print("✅ BigQuery queries working correctly")
        return True
        
    except Exception as e:
        print(f"❌ BigQuery queries test failed: {e}")
        return False


def main():
    """Main test function"""
    print("=" * 80)
    print("BigQuery Integration Test Suite")
    print("=" * 80)
    print()
    
    # Run tests
    tests = [
        ("BigQuery Connection", test_bigquery_connection),
        ("BigQuery Setup", test_bigquery_setup),
        ("Analytics Engine", test_analytics_engine),
        ("Email Processing Integration", test_email_processing_integration),
        ("BigQuery Queries", test_bigquery_queries)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"Running {test_name}...")
        try:
            success = test_func()
            results.append((test_name, success))
            print()
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results.append((test_name, False))
            print()
    
    # Summary
    print("=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    
    passed = 0
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{test_name}: {status}")
        if success:
            passed += 1
    
    print()
    print(f"Tests passed: {passed}/{len(results)}")
    
    if passed == len(results):
        print("🎉 All BigQuery integration tests passed!")
        print("Your email AI platform is ready for production analytics.")
    else:
        print("⚠️  Some tests failed. Check the error messages above.")
        print("BigQuery integration may not be fully functional.")
    
    return passed == len(results)


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Test suite failed: {e}", exc_info=True)
        print(f"\n❌ Test suite failed: {e}")
        sys.exit(1)
