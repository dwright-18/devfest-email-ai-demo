#!/usr/bin/env python3
"""
Diagnose BigQuery Insertion Issues
Checks why emails aren't being stored in BigQuery
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def check_bigquery_initialization():
    """Check if BigQuery service initializes correctly"""
    print("=" * 60)
    print("1. Checking BigQuery Service Initialization")
    print("=" * 60)
    
    try:
        from services.bigquery_service import BigQueryService
        
        project_id = "devfest-demo-473414"
        print(f"Initializing BigQuery service with project: {project_id}")
        
        service = BigQueryService(project_id=project_id, dataset_id="email_analytics")
        
        print(f"Service available: {service.is_available()}")
        
        if not service.is_available():
            print("❌ BigQuery service is NOT available")
            print("\nPossible reasons:")
            print("  1. credentials.json is missing or invalid")
            print("  2. BigQuery library not installed")
            print("  3. Authentication failed")
            print("\nTo fix:")
            print("  1. Verify credentials.json exists and is valid")
            print("  2. Check if google-cloud-bigquery is installed")
            print("  3. Run: python test_bigquery_connection.py")
            return False
        else:
            print("✅ BigQuery service is available")
            return True
            
    except Exception as e:
        print(f"❌ Error initializing BigQuery service: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_tables_exist():
    """Check if BigQuery tables exist"""
    print("\n" + "=" * 60)
    print("2. Checking if BigQuery Tables Exist")
    print("=" * 60)
    
    try:
        from services.bigquery_service import BigQueryService
        
        project_id = "devfest-demo-473414"
        service = BigQueryService(project_id=project_id, dataset_id="email_analytics")
        
        if not service.is_available():
            print("❌ Cannot check tables - service not available")
            return False
        
        # Try to create tables
        print("Attempting to create/verify tables...")
        result = service.create_dataset_and_tables()
        
        if result:
            print("✅ Tables exist or were created successfully")
        else:
            print("❌ Failed to create/verify tables")
        
        return result
        
    except Exception as e:
        print(f"❌ Error checking tables: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_insert_sample_data():
    """Test inserting sample data into BigQuery"""
    print("\n" + "=" * 60)
    print("3. Testing BigQuery Data Insertion")
    print("=" * 60)
    
    try:
        from services.bigquery_service import BigQueryService
        from datetime import datetime, timedelta
        
        project_id = "devfest-demo-473414"
        service = BigQueryService(project_id=project_id, dataset_id="email_analytics")
        
        if not service.is_available():
            print("❌ Cannot test insertion - service not available")
            return False
        
        # Create a mock processed email
        class MockEmailData:
            def __init__(self):
                self.thread_id = "test_thread_123"
        
        class MockProcessedEmail:
            def __init__(self):
                self.date = datetime.now()
                self.message_id = "test_msg_" + datetime.now().strftime("%Y%m%d%H%M%S")
                self.email_data = MockEmailData()
                self.sender = "test@example.com"
                self.subject = "Test Email for BigQuery Insertion"
                self.category = "CUSTOMER_INQUIRY"
                self.priority = "MEDIUM"
                self.confidence = 0.85
                self.tracking_number = "TEST-" + datetime.now().strftime("%Y%m%d%H%M%S")
                self.processing_time_ms = 150
                self.response_due = datetime.now() + timedelta(hours=24)
                self.actions_taken = ["classified", "tracking_assigned"]
        
        mock_email = MockProcessedEmail()
        classification_details = {
            'method': 'test',
            'ai_model': None,
            'matched_keywords': ['test']
        }
        
        print("Attempting to insert test email...")
        success = service.log_email_processing(mock_email, classification_details)
        
        if success:
            print(f"✅ Test email inserted successfully: {mock_email.tracking_number}")
            print("   Check BigQuery console to verify data appears")
        else:
            print("❌ Failed to insert test email")
            print("   Check terminal logs for error details")
        
        return success
        
    except Exception as e:
        print(f"❌ Error testing insertion: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_actual_email_processing():
    """Check if email processing actually calls BigQuery logging"""
    print("\n" + "=" * 60)
    print("4. Checking Email Processing Flow")
    print("=" * 60)
    
    try:
        from processor import EmailProcessor
        from services.gmail_service import GmailService
        
        print("Initializing email processor...")
        processor = EmailProcessor(project_id="devfest-demo-473414")
        
        # Check if analytics engine is using BigQuery
        analytics = processor.analytics
        bigquery_available = analytics.bigquery_service.is_available()
        
        print(f"Analytics engine BigQuery available: {bigquery_available}")
        
        if not bigquery_available:
            print("⚠️  Analytics engine is in DEMO MODE")
            print("   Emails will NOT be stored in BigQuery")
            print("   They will only be stored in memory/demo data")
            return False
        
        # Check Gmail authentication
        gmail = GmailService()
        if not gmail.is_authenticated():
            print("⚠️  Gmail is not authenticated")
            print("   Cannot process real emails without Gmail auth")
            print("   Run: python test_gmail_auth.py")
            return False
        
        print("✅ Email processor ready")
        print("   BigQuery logging should work when processing emails")
        return True
        
    except Exception as e:
        print(f"❌ Error checking email processing: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_data_in_bigquery():
    """Check if there's any data in BigQuery"""
    print("\n" + "=" * 60)
    print("5. Checking Data in BigQuery")
    print("=" * 60)
    
    try:
        from services.bigquery_service import BigQueryService
        
        project_id = "devfest-demo-473414"
        service = BigQueryService(project_id=project_id, dataset_id="email_analytics")
        
        if not service.is_available():
            print("❌ Cannot check data - service not available")
            return False
        
        # Query for email count
        query = f"""
        SELECT COUNT(*) as total
        FROM `{project_id}.email_analytics.email_processing`
        """
        
        print("Querying BigQuery for email count...")
        results = service.client.query(query).result()
        total = next(results).total
        
        print(f"Total emails in BigQuery: {total}")
        
        if total == 0:
            print("⚠️  No emails found in BigQuery")
            print("   This could mean:")
            print("   - No emails have been processed yet")
            print("   - Emails are being processed but not logged")
            print("   - There were errors during insertion")
        else:
            print(f"✅ Found {total} emails in BigQuery")
        
        # Get recent emails
        recent_query = f"""
        SELECT 
            timestamp,
            tracking_number,
            category,
            subject
        FROM `{project_id}.email_analytics.email_processing`
        ORDER BY timestamp DESC
        LIMIT 5
        """
        
        print("\nMost recent emails:")
        recent_results = service.client.query(recent_query).result()
        for i, row in enumerate(recent_results, 1):
            print(f"   {i}. {row.tracking_number} | {row.category} | {row.subject[:50]}")
        
        return total > 0
        
    except Exception as e:
        print(f"❌ Error checking BigQuery data: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all diagnostics"""
    print("\n" + "🔍 DIAGNOSING BIGQUERY INSERTION ISSUES" + "\n")
    
    results = {
        'initialization': check_bigquery_initialization(),
        'tables_exist': check_tables_exist(),
        'insert_works': test_insert_sample_data(),
        'processing_flow': check_actual_email_processing(),
        'data_exists': check_data_in_bigquery()
    }
    
    print("\n" + "=" * 60)
    print("DIAGNOSIS SUMMARY")
    print("=" * 60)
    
    if not results['initialization']:
        print("\n❌ MAIN ISSUE: BigQuery service is not initializing")
        print("\n   SOLUTION:")
        print("   1. Check credentials.json exists and is valid")
        print("   2. Verify google-cloud-bigquery is installed: pip install google-cloud-bigquery")
        print("   3. Check authentication: python test_bigquery_connection.py")
        return
    
    if not results['tables_exist']:
        print("\n❌ ISSUE: BigQuery tables don't exist")
        print("\n   SOLUTION:")
        print("   The tables should be created automatically")
        print("   Check Google Cloud Console for errors")
        return
    
    if not results['insert_works']:
        print("\n❌ ISSUE: Cannot insert data into BigQuery")
        print("\n   SOLUTION:")
        print("   1. Check terminal output for specific error messages")
        print("   2. Verify service account has BigQuery Data Editor role")
        print("   3. Check table schema matches data being inserted")
        return
    
    if not results['processing_flow']:
        print("\n⚠️  WARNING: Email processing may not use BigQuery")
        print("\n   SOLUTION:")
        print("   Ensure BigQuery is available before processing emails")
        return
    
    if not results['data_exists']:
        print("\n⚠️  WARNING: No data found in BigQuery")
        print("\n   This could mean:")
        print("   1. Emails haven't been processed yet")
        print("   2. Processing happened but logging failed silently")
        print("   3. Data was inserted but query is timing out")
        print("\n   SOLUTION:")
        print("   1. Process some emails: python run_demo.py")
        print("   2. Check terminal logs for 'Logged processing data' messages")
        print("   3. Wait 5-10 seconds after processing (streaming insert delay)")
        print("   4. Check BigQuery console: https://console.cloud.google.com/bigquery")
    else:
        print("\n✅ BigQuery appears to be working correctly!")
        print("   If dashboard still doesn't show data:")
        print("   1. Wait a few seconds for streaming inserts to be queryable")
        print("   2. Click the Refresh button on dashboard")
        print("   3. Check browser console for JavaScript errors")

if __name__ == "__main__":
    main()

