#!/usr/bin/env python3
"""
Fix BigQuery Data Upload Issues
Diagnoses and fixes common problems preventing data upload to BigQuery
"""

import sys
import os
from pathlib import Path
from datetime import datetime, timedelta

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

import logging

# Configure logging to see what's happening
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def check_project_id():
    """Check if project ID is set"""
    print("=" * 80)
    print("1. Checking Project ID Configuration")
    print("=" * 80)
    
    project_id = os.getenv('GOOGLE_CLOUD_PROJECT')
    default_project = "devfest-demo-473414"
    
    if project_id:
        print(f"✅ GOOGLE_CLOUD_PROJECT environment variable: {project_id}")
    else:
        print(f"⚠️  GOOGLE_CLOUD_PROJECT not set")
        print(f"   Using default: {default_project}")
        print(f"\n💡 To set: export GOOGLE_CLOUD_PROJECT={default_project}")
        project_id = default_project
    
    return project_id

def check_bigquery_service(project_id):
    """Check BigQuery service initialization"""
    print("\n" + "=" * 80)
    print("2. Checking BigQuery Service")
    print("=" * 80)
    
    try:
        from services.bigquery_service import BigQueryService
        
        print(f"Initializing BigQueryService with project: {project_id}")
        service = BigQueryService(project_id=project_id, dataset_id="email_analytics")
        
        if service.client is None:
            print("❌ BigQuery client is None - service not available")
            print("\nPossible causes:")
            print("  1. Authentication not set up")
            print("  2. Project ID incorrect")
            print("  3. BigQuery library not installed")
            print("\n💡 Solutions:")
            print("  1. Run: gcloud auth application-default login")
            print("  2. Verify project ID in Google Cloud Console")
            print("  3. Check: pip install google-cloud-bigquery")
            return None, False
        
        if not service.is_available():
            print("❌ BigQuery service reports as unavailable")
            return service, False
        
        print("✅ BigQuery service is available")
        print(f"   Project: {service.project_id}")
        print(f"   Dataset: {service.dataset_id}")
        return service, True
        
    except Exception as e:
        print(f"❌ Error initializing BigQuery service: {e}")
        import traceback
        traceback.print_exc()
        return None, False

def check_tables(service):
    """Check and create BigQuery tables"""
    print("\n" + "=" * 80)
    print("3. Checking BigQuery Tables")
    print("=" * 80)
    
    if not service:
        print("❌ Cannot check tables - service not available")
        return False
    
    try:
        print("Creating/verifying dataset and tables...")
        success = service.create_dataset_and_tables()
        
        if success:
            print("✅ Tables exist or created successfully")
        else:
            print("❌ Failed to create tables")
        
        # Verify tables exist
        try:
            table_id = f"{service.project_id}.{service.dataset_id}.email_processing"
            table = service.client.get_table(table_id)
            print(f"✅ Verified table exists: {table_id}")
            print(f"   Rows: {table.num_rows}")
            return True
        except Exception as e:
            print(f"❌ Table verification failed: {e}")
            return False
        
    except Exception as e:
        print(f"❌ Error checking tables: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_data_insertion(service):
    """Test inserting sample data"""
    print("\n" + "=" * 80)
    print("4. Testing Data Insertion")
    print("=" * 80)
    
    if not service:
        print("❌ Cannot test insertion - service not available")
        return False
    
    try:
        # Create mock processed email
        class MockEmailData:
            def __init__(self):
                self.thread_id = f"test_thread_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        class MockProcessedEmail:
            def __init__(self):
                self.date = datetime.now()
                self.message_id = f"test_msg_{datetime.now().strftime('%Y%m%d%H%M%S')}"
                self.email_data = MockEmailData()
                self.sender = "test@example.com"
                self.subject = "Test Email for BigQuery Upload Fix"
                self.category = "CUSTOMER_INQUIRY"
                self.priority = "MEDIUM"
                self.confidence = 0.95
                self.tracking_number = f"TEST-{datetime.now().strftime('%Y%m%d%H%M%S')}"
                self.processing_time_ms = 150
                self.response_due = datetime.now() + timedelta(hours=24)
                self.actions_taken = ["classified", "tracking_assigned", "bigquery_logged"]
        
        mock_email = MockProcessedEmail()
        classification_details = {
            'method': 'test',
            'ai_model': None,
            'matched_keywords': ['test', 'bigquery']
        }
        
        print(f"Inserting test email: {mock_email.tracking_number}")
        print(f"  Category: {mock_email.category}")
        print(f"  Confidence: {mock_email.confidence:.2%}")
        
        success = service.log_email_processing(mock_email, classification_details)
        
        if success:
            print(f"✅ Test email inserted successfully!")
            print(f"   Tracking: {mock_email.tracking_number}")
            print(f"   Note: Data may take 1-10 seconds to be queryable (streaming insert)")
            return True
        else:
            print("❌ Failed to insert test email")
            print("   Check logs above for error details")
            return False
        
    except Exception as e:
        print(f"❌ Error testing insertion: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_analytics_engine(project_id):
    """Check analytics engine configuration"""
    print("\n" + "=" * 80)
    print("5. Checking Analytics Engine")
    print("=" * 80)
    
    try:
        from analytics import AnalyticsEngine
        
        print(f"Initializing AnalyticsEngine with project: {project_id}")
        analytics = AnalyticsEngine(project_id=project_id)
        
        if analytics.bigquery_service.is_available():
            print("✅ Analytics engine is using BigQuery")
            print(f"   Project: {analytics.bigquery_service.project_id}")
            print(f"   Dataset: {analytics.bigquery_service.dataset_id}")
            return True
        else:
            print("❌ Analytics engine is NOT using BigQuery")
            print("   It's running in DEMO MODE")
            print("   Data will NOT be stored in BigQuery")
            print("\n💡 Fix: Ensure BigQuery service is available")
            return False
        
    except Exception as e:
        print(f"❌ Error checking analytics engine: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_email_processor(project_id):
    """Check if EmailProcessor is configured correctly"""
    print("\n" + "=" * 80)
    print("6. Checking Email Processor Configuration")
    print("=" * 80)
    
    try:
        from processor import EmailProcessor
        
        print(f"Initializing EmailProcessor with project: {project_id}")
        processor = EmailProcessor(project_id=project_id)
        
        # Check if analytics engine has BigQuery
        if processor.analytics.bigquery_service.is_available():
            print("✅ EmailProcessor is configured correctly")
            print("   Analytics engine has BigQuery available")
            print("   Emails will be logged to BigQuery when processed")
            return True
        else:
            print("⚠️  EmailProcessor analytics engine does NOT have BigQuery")
            print("   Emails will NOT be logged to BigQuery")
            print("\n💡 This is the likely cause of your issue!")
            return False
        
    except Exception as e:
        print(f"❌ Error checking email processor: {e}")
        import traceback
        traceback.print_exc()
        return False

def verify_data_in_bigquery(service):
    """Verify data exists in BigQuery"""
    print("\n" + "=" * 80)
    print("7. Verifying Data in BigQuery")
    print("=" * 80)
    
    if not service:
        print("❌ Cannot verify data - service not available")
        return False
    
    try:
        # Query for email count
        query = f"""
        SELECT COUNT(*) as total
        FROM `{service.project_id}.{service.dataset_id}.email_processing`
        """
        
        print("Querying BigQuery for email count...")
        query_job = service.client.query(query)
        results = query_job.result()
        row = next(results)
        total = row.total
        
        print(f"📊 Total emails in BigQuery: {total}")
        
        if total == 0:
            print("⚠️  No emails found in BigQuery")
            print("   This confirms data is not being uploaded")
        else:
            print(f"✅ Found {total} emails in BigQuery")
            
            # Show recent emails
            recent_query = f"""
            SELECT 
                timestamp,
                tracking_number,
                category,
                subject
            FROM `{service.project_id}.{service.dataset_id}.email_processing`
            ORDER BY timestamp DESC
            LIMIT 5
            """
            
            print("\nMost recent emails:")
            recent_results = service.client.query(recent_query).result()
            for i, row in enumerate(recent_results, 1):
                print(f"   {i}. {row.tracking_number} | {row.category} | {row.subject[:50]}")
        
        return total > 0
        
    except Exception as e:
        print(f"❌ Error verifying data: {e}")
        import traceback
        traceback.print_exc()
        return False

def fix_run_demo():
    """Fix run_demo.py to pass project_id"""
    print("\n" + "=" * 80)
    print("8. Fixing run_demo.py")
    print("=" * 80)
    
    run_demo_path = Path(__file__).parent / "run_demo.py"
    
    if not run_demo_path.exists():
        print("⚠️  run_demo.py not found")
        return False
    
    try:
        content = run_demo_path.read_text()
        
        # Check if it's already fixed
        if 'EmailProcessor(project_id=' in content:
            print("✅ run_demo.py already passes project_id")
            return True
        
        # Find the EmailProcessor() call and fix it
        import re
        project_id = os.getenv('GOOGLE_CLOUD_PROJECT', 'devfest-demo-473414')
        
        # Replace EmailProcessor() with EmailProcessor(project_id=...)
        old_pattern = r'processor = EmailProcessor\(\)'
        new_replacement = f'processor = EmailProcessor(project_id="{project_id}")'
        
        if old_pattern in content:
            new_content = re.sub(old_pattern, new_replacement, content)
            run_demo_path.write_text(new_content)
            print(f"✅ Fixed run_demo.py to pass project_id: {project_id}")
            print("   Processor will now use BigQuery")
            return True
        else:
            print("⚠️  Could not find EmailProcessor() call to fix")
            print("   You may need to manually update run_demo.py")
            print(f"   Change: processor = EmailProcessor()")
            print(f"   To: processor = EmailProcessor(project_id=\"{project_id}\")")
            return False
        
    except Exception as e:
        print(f"❌ Error fixing run_demo.py: {e}")
        return False

def main():
    """Run all diagnostic checks and fixes"""
    print("\n" + "=" * 80)
    print("🔧 BIGQUERY UPLOAD FIX DIAGNOSTIC")
    print("=" * 80)
    print()
    
    # Step 1: Check project ID
    project_id = check_project_id()
    
    # Step 2: Check BigQuery service
    service, service_ok = check_bigquery_service(project_id)
    
    # Step 3: Check tables
    tables_ok = False
    if service_ok:
        tables_ok = check_tables(service)
    
    # Step 4: Test insertion
    insertion_ok = False
    if service_ok and tables_ok:
        insertion_ok = test_data_insertion(service)
    
    # Step 5: Check analytics engine
    analytics_ok = check_analytics_engine(project_id)
    
    # Step 6: Check email processor
    processor_ok = check_email_processor(project_id)
    
    # Step 7: Verify data
    data_exists = False
    if service_ok:
        data_exists = verify_data_in_bigquery(service)
    
    # Step 8: Fix run_demo.py
    fix_run_demo()
    
    # Summary
    print("\n" + "=" * 80)
    print("DIAGNOSIS SUMMARY")
    print("=" * 80)
    
    issues = []
    if not service_ok:
        issues.append("BigQuery service is not available")
    if not tables_ok:
        issues.append("BigQuery tables don't exist")
    if not insertion_ok:
        issues.append("Cannot insert data into BigQuery")
    if not analytics_ok:
        issues.append("Analytics engine is not using BigQuery")
    if not processor_ok:
        issues.append("EmailProcessor is not configured with BigQuery")
    
    if not issues:
        print("✅ All checks passed!")
        if data_exists:
            print("✅ Data exists in BigQuery")
            print("\n💡 If you're still not seeing data:")
            print("   1. Wait 5-10 seconds after processing (streaming insert delay)")
            print("   2. Refresh the dashboard")
            print("   3. Check BigQuery console directly")
        else:
            print("⚠️  No data found, but system is configured correctly")
            print("   Process some emails to upload data:")
            print(f"   python run_demo.py")
    else:
        print("❌ Issues found:")
        for i, issue in enumerate(issues, 1):
            print(f"   {i}. {issue}")
        
        print("\n🔧 RECOMMENDED FIXES:")
        print("=" * 80)
        
        if not service_ok:
            print("\n1. Fix BigQuery Authentication:")
            print("   gcloud auth application-default login")
            print(f"   export GOOGLE_CLOUD_PROJECT={project_id}")
        
        if not analytics_ok or not processor_ok:
            print("\n2. Always pass project_id when creating EmailProcessor:")
            print(f"   processor = EmailProcessor(project_id=\"{project_id}\")")
            print("   (This has been fixed in run_demo.py)")
        
        if not tables_ok:
            print("\n3. Create BigQuery tables:")
            print(f"   python -c \"from src.services.bigquery_service import BigQueryService; BigQueryService(project_id='{project_id}').create_dataset_and_tables()\"")
        
        print("\n4. Test the fix:")
        print(f"   python run_demo.py")
        print("   (Should now upload data to BigQuery)")
    
    print("\n" + "=" * 80)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nDiagnostic interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Diagnostic failed: {e}", exc_info=True)
        print(f"\n❌ Diagnostic failed: {e}")
        sys.exit(1)

