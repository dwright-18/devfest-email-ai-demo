#!/usr/bin/env python3
"""
BigQuery Setup Script
Sets up BigQuery dataset and tables for email analytics
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from services.bigquery_service import BigQueryService
from config.settings import Config
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def setup_bigquery():
    """Set up BigQuery dataset and tables"""
    print("=" * 80)
    print("BigQuery Setup for Email AI Analytics")
    print("=" * 80)
    print()
    
    # Get project ID
    project_id = Config.GOOGLE_CLOUD_PROJECT
    if not project_id:
        print("❌ Error: GOOGLE_CLOUD_PROJECT not set in environment variables")
        print("Please set GOOGLE_CLOUD_PROJECT in your .env file or environment")
        return False
    
    print(f"📊 Setting up BigQuery for project: {project_id}")
    print()
    
    try:
        # Initialize BigQuery service
        bigquery_service = BigQueryService(project_id=project_id)
        
        # Test connection
        print("🔗 Testing BigQuery connection...")
        if not bigquery_service.test_connection():
            print("❌ BigQuery connection failed")
            print("Please check your Google Cloud credentials and project ID")
            return False
        print("✅ BigQuery connection successful")
        print()
        
        # Create dataset and tables
        print("📋 Creating dataset and tables...")
        if bigquery_service.create_dataset_and_tables():
            print("✅ BigQuery setup completed successfully!")
            print()
            print("Created tables:")
            print("  • email_processing - Core email processing events")
            print("  • category_analytics - Category distribution and trends")
            print("  • performance_metrics - System performance data")
            print("  • roi_analytics - ROI calculations and cost tracking")
            print()
            print("🎉 Your email AI platform is now ready for production analytics!")
            return True
        else:
            print("❌ Failed to create BigQuery tables")
            return False
            
    except Exception as e:
        print(f"❌ BigQuery setup failed: {e}")
        print()
        print("Troubleshooting:")
        print("  1. Ensure you have BigQuery API enabled")
        print("  2. Check your Google Cloud credentials")
        print("  3. Verify your project ID is correct")
        print("  4. Make sure you have BigQuery permissions")
        return False


def test_bigquery_queries():
    """Test BigQuery queries with sample data"""
    print("🧪 Testing BigQuery queries...")
    
    project_id = Config.GOOGLE_CLOUD_PROJECT
    if not project_id:
        print("❌ Project ID not configured")
        return False
    
    try:
        bigquery_service = BigQueryService(project_id=project_id)
        
        if not bigquery_service.is_available():
            print("❌ BigQuery not available")
            return False
        
        # Test basic queries
        print("  • Testing processing stats query...")
        stats = bigquery_service.get_processing_stats(days=30)
        print(f"    Found {stats.get('total_emails', 0)} emails in last 30 days")
        
        print("  • Testing category insights query...")
        insights = bigquery_service.get_category_insights(days=30)
        print(f"    Found {insights.get('total_categories', 0)} categories")
        
        print("  • Testing performance metrics query...")
        metrics = bigquery_service.get_performance_metrics(days=7)
        print(f"    Processing efficiency: {metrics.get('processing_efficiency', 'Unknown')}")
        
        print("✅ All BigQuery queries working correctly!")
        return True
        
    except Exception as e:
        print(f"❌ BigQuery query test failed: {e}")
        return False


def main():
    """Main setup function"""
    try:
        # Setup BigQuery
        setup_success = setup_bigquery()
        
        if setup_success:
            print()
            print("🧪 Running BigQuery tests...")
            test_success = test_bigquery_queries()
            
            if test_success:
                print()
                print("=" * 80)
                print("🎉 BigQuery Setup Complete!")
                print("=" * 80)
                print()
                print("Next steps:")
                print("  1. Run the email processor: python run_demo.py")
                print("  2. Check BigQuery console: https://console.cloud.google.com/bigquery")
                print("  3. View analytics data in the email_analytics dataset")
                print()
            else:
                print("⚠️  Setup completed but query tests failed")
        else:
            print("❌ BigQuery setup failed")
            return False
        
        return setup_success
        
    except KeyboardInterrupt:
        print("\n\nSetup interrupted by user")
        return False
    except Exception as e:
        logger.error(f"Setup failed: {e}", exc_info=True)
        print(f"\n❌ Error: {e}")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
