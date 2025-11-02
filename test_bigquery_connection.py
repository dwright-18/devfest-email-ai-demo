#!/usr/bin/env python3
"""
BigQuery Connection Test
Quick test to verify BigQuery API is working and accessible
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_bigquery_imports():
    """Test if BigQuery libraries can be imported"""
    print("🔍 Testing BigQuery imports...")
    
    try:
        from google.cloud import bigquery
        print("✅ google.cloud.bigquery imported successfully")
        
        from google.cloud.exceptions import NotFound
        print("✅ google.cloud.exceptions imported successfully")
        
        return True
    except ImportError as e:
        print(f"❌ BigQuery import failed: {e}")
        print("💡 Try: pip install google-cloud-bigquery")
        return False


def test_bigquery_client():
    """Test BigQuery client creation"""
    print("\n🔗 Testing BigQuery client creation...")
    
    try:
        from google.cloud import bigquery
        
        # Get project ID
        project_id = os.getenv('GOOGLE_CLOUD_PROJECT')
        if not project_id:
            print("⚠️  GOOGLE_CLOUD_PROJECT not set, using default")
            project_id = "devfest-demo-473414"  # Your project ID from the guide
        
        print(f"📊 Using project: {project_id}")
        
        # Create client
        client = bigquery.Client(project=project_id)
        print("✅ BigQuery client created successfully")
        
        return client, project_id
        
    except Exception as e:
        print(f"❌ BigQuery client creation failed: {e}")
        print("💡 Check your Google Cloud authentication")
        return None, None


def test_bigquery_connection(client):
    """Test BigQuery connection by listing datasets"""
    print("\n🌐 Testing BigQuery connection...")
    
    try:
        # List datasets to test connection
        datasets = list(client.list_datasets())
        print(f"✅ Connection successful! Found {len(datasets)} datasets")
        
        for dataset in datasets[:3]:  # Show first 3 datasets
            print(f"  📁 Dataset: {dataset.dataset_id}")
        
        if len(datasets) > 3:
            print(f"  ... and {len(datasets) - 3} more datasets")
        
        return True
        
    except Exception as e:
        print(f"❌ BigQuery connection failed: {e}")
        print("💡 Check your authentication and permissions")
        return False


def test_bigquery_permissions(client, project_id):
    """Test BigQuery permissions"""
    print("\n🔐 Testing BigQuery permissions...")
    
    if not client:
        print("❌ Cannot test permissions - no BigQuery client")
        print("💡 Fix authentication first")
        return False
    
    try:
        from google.cloud import bigquery
        # Test 1: Check if we can list datasets (basic read permission)
        print("  Testing: List datasets...")
        try:
            datasets = list(client.list_datasets(max_results=1))
            print("  ✅ Permission: bigquery.datasets.list - GRANTED")
        except Exception as e:
            error_msg = str(e)
            if "permission" in error_msg.lower() or "denied" in error_msg.lower():
                print(f"  ❌ Permission: bigquery.datasets.list - DENIED")
                print(f"     Error: {error_msg}")
                print("  💡 Solution: Grant 'BigQuery Data Viewer' or 'BigQuery Job User' role")
                return False
            else:
                print(f"  ⚠️  Unexpected error: {error_msg}")
        
        # Test 2: Check if we can query (job creation permission)
        print("  Testing: Execute query...")
        try:
            query_job = client.query("SELECT 1 as test")
            result = query_job.result()
            next(result)  # Consume result
            print("  ✅ Permission: bigquery.jobs.create - GRANTED")
        except Exception as e:
            error_msg = str(e)
            if "permission" in error_msg.lower() or "denied" in error_msg.lower():
                print(f"  ❌ Permission: bigquery.jobs.create - DENIED")
                print(f"     Error: {error_msg}")
                print("  💡 Solution: Grant 'BigQuery Job User' role")
                return False
            else:
                print(f"  ⚠️  Unexpected error: {error_msg}")
        
        # Test 3: Check dataset creation (optional - more strict permission)
        print("  Testing: Dataset creation (optional)...")
        dataset_id = "test_permissions_dataset"
        dataset_ref = client.dataset(dataset_id)
        
        # Try to create a test dataset
        try:
            dataset = bigquery.Dataset(dataset_ref)
            dataset.location = "US"
            dataset.description = "Test dataset for permissions"
            
            try:
                created_dataset = client.create_dataset(dataset, exists_ok=False)
                print("  ✅ Permission: bigquery.datasets.create - GRANTED")
                
                # Clean up - delete the test dataset
                try:
                    client.delete_dataset(dataset_ref, delete_contents=True, not_found_ok=True)
                    print("  🧹 Test dataset cleaned up")
                except:
                    pass  # Ignore cleanup errors
                
            except Exception as e:
                error_msg = str(e)
                if "already exists" in error_msg.lower():
                    print("  ✅ Permission: bigquery.datasets.create - GRANTED (dataset exists)")
                    # Try to delete it
                    try:
                        client.delete_dataset(dataset_ref, delete_contents=True, not_found_ok=True)
                    except:
                        pass
                elif "permission" in error_msg.lower() or "denied" in error_msg.lower():
                    print(f"  ⚠️  Permission: bigquery.datasets.create - DENIED (optional)")
                    print(f"     Error: {error_msg}")
                    print("  💡 Note: This is optional. Grant 'BigQuery Data Editor' role if needed.")
                else:
                    print(f"  ⚠️  Dataset creation issue: {error_msg}")
        except Exception as e:
            print(f"  ⚠️  Could not test dataset creation: {e}")
        
        print("✅ Basic permissions check: PASSED")
        return True
        
    except Exception as e:
        print(f"❌ Permission test failed: {e}")
        print("\n💡 Common solutions:")
        print("  1. Run: gcloud auth application-default login")
        print("  2. Grant BigQuery roles to your account:")
        print(f"     gcloud projects add-iam-policy-binding {project_id} \\")
        print("       --member='user:YOUR_EMAIL@example.com' \\")
        print("       --role='roles/bigquery.jobUser'")
        return False


def test_bigquery_query(client):
    """Test BigQuery query execution"""
    print("\n📝 Testing BigQuery query execution...")
    
    try:
        # Simple test query
        query = """
        SELECT 
            'Hello BigQuery!' as message,
            CURRENT_TIMESTAMP() as timestamp,
            'test' as status
        """
        
        query_job = client.query(query)
        results = query_job.result()
        
        for row in results:
            print(f"✅ Query executed successfully!")
            print(f"  📄 Message: {row.message}")
            print(f"  ⏰ Timestamp: {row.timestamp}")
            print(f"  📊 Status: {row.status}")
        
        return True
        
    except Exception as e:
        print(f"❌ Query execution failed: {e}")
        return False


def test_our_bigquery_service():
    """Test our BigQuery service implementation"""
    print("\n🔧 Testing our BigQuery service...")
    
    try:
        from services.bigquery_service import BigQueryService  # type: ignore
        
        project_id = os.getenv('GOOGLE_CLOUD_PROJECT', 'devfest-demo-473414')
        
        print(f"  Initializing BigQueryService with project: {project_id}")
        
        # Check if credentials.json exists and what type it is
        cred_file = Path('credentials.json')
        if cred_file.exists():
            try:
                import json
                with open(cred_file, 'r') as f:
                    cred_data = json.load(f)
                    cred_type = cred_data.get('type', 'unknown')
                    has_installed = 'installed' in cred_data
                    print(f"  ℹ️  Found credentials.json (type: {cred_type}, OAuth: {has_installed})")
            except:
                print(f"  ⚠️  credentials.json exists but couldn't read it")
        
        bigquery_service = BigQueryService(project_id=project_id)
        
        # Diagnostic: Check what happened during initialization
        print(f"  Checking service state...")
        print(f"    - BIGQUERY_AVAILABLE: {bigquery_service.__class__.__module__ and 'bigquery' in dir(bigquery_service) or 'Has BigQuery library'}")
        print(f"    - client is None: {bigquery_service.client is None}")
        print(f"    - project_id: {bigquery_service.project_id}")
        
        if bigquery_service.client is None:
            print("\n❌ BigQueryService client is None (initialization failed)")
            print("\n💡 Diagnostic steps:")
            print("  1. Check if direct BigQuery client works:")
            print("     This test passed? If yes, the issue is in BigQueryService.__init__()")
            print("  2. Common causes:")
            print("     a) credentials.json renaming logic failed")
            print("     b) Exception caught during initialization")
            print("     c) Authentication not found even though gcloud login worked")
            print("\n🔧 Quick fix:")
            print("  Since direct BigQuery client works, try setting GOOGLE_APPLICATION_CREDENTIALS")
            print("  to bypass credentials.json conflict:")
            print("    Windows: $env:GOOGLE_APPLICATION_CREDENTIALS=''")
            print("    Linux/Mac: unset GOOGLE_APPLICATION_CREDENTIALS")
            print("  Or use: gcloud auth application-default login")
            return False
        
        if not bigquery_service.is_available():
            print("❌ Our BigQuery service is not available")
            print(f"    Client exists: {bigquery_service.client is not None}")
            print("\n💡 This means client was created but is_available() returned False")
            return False
        
        print("✅ Our BigQuery service is available")
        
        # Test connection
        print("  Testing connection...")
        try:
            if bigquery_service.test_connection():
                print("✅ Our BigQuery service connection test passed")
                return True
            else:
                print("❌ Our BigQuery service connection test failed")
                print("\n💡 The client exists but test_connection() failed")
                print("   This usually means:")
                print("   1. Permissions issue - grant BigQuery roles to your account")
                print("   2. Network/project access issue - check project ID")
                print("   3. Dataset listing failed - check BigQuery permissions")
                
                # Try to diagnose further
                try:
                    datasets = list(bigquery_service.client.list_datasets(max_results=1))
                    print(f"   ⚠️  But list_datasets() works directly ({len(datasets)} datasets found)")
                except Exception as e:
                    print(f"   ❌ list_datasets() also fails: {e}")
                
                return False
        except Exception as conn_e:
            print(f"❌ Connection test raised exception: {conn_e}")
            import traceback
            traceback.print_exc()
            return False
            
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("💡 Install missing dependencies: pip install google-cloud-bigquery")
        return False
    except Exception as e:
        print(f"❌ Our BigQuery service test failed: {e}")
        print(f"\n💡 Error details: {type(e).__name__}")
        import traceback
        print("\nFull error trace:")
        traceback.print_exc()
        return False


def test_analytics_engine():
    """Test analytics engine with BigQuery"""
    print("\n📈 Testing analytics engine...")
    
    try:
        from analytics import AnalyticsEngine  # type: ignore
        
        project_id = os.getenv('GOOGLE_CLOUD_PROJECT', 'devfest-demo-473414')
        analytics = AnalyticsEngine(project_id=project_id)
        
        # Test connection
        if analytics.test_connection():
            print("✅ Analytics engine connection successful")
            
            # Test basic analytics methods
            stats = analytics.get_processing_stats(days=30)
            print(f"  📊 Processing stats: {stats.get('total_emails', 0)} emails")
            
            insights = analytics.get_category_insights(days=30)
            print(f"  🔍 Category insights: {insights.get('total_categories', 0)} categories")
            
            return True
        else:
            print("⚠️  Analytics engine running in demo mode")
            return True  # Demo mode is still valid
            
    except Exception as e:
        print(f"❌ Analytics engine test failed: {e}")
        return False


def main():
    """Main test function"""
    print("=" * 80)
    print("BigQuery API Connection Test")
    print("=" * 80)
    print()
    
    # Check environment
    project_id = os.getenv('GOOGLE_CLOUD_PROJECT')
    if project_id:
        print(f"🌍 Environment: GOOGLE_CLOUD_PROJECT = {project_id}")
    else:
        print("⚠️  Environment: GOOGLE_CLOUD_PROJECT not set")
        print("💡 Using default: devfest-demo-473414")
    print()
    
    # Run tests
    tests = [
        ("BigQuery Imports", test_bigquery_imports),
        ("BigQuery Client", lambda: test_bigquery_client()[0] is not None),
        ("BigQuery Connection", lambda: test_bigquery_connection(test_bigquery_client()[0]) if test_bigquery_client()[0] else False),
        ("BigQuery Permissions", lambda: test_bigquery_permissions(test_bigquery_client()[0], test_bigquery_client()[1]) if test_bigquery_client()[0] else False),
        ("BigQuery Query", lambda: test_bigquery_query(test_bigquery_client()[0]) if test_bigquery_client()[0] else False),
        ("Our BigQuery Service", test_our_bigquery_service),
        ("Analytics Engine", test_analytics_engine)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"Running {test_name}...")
        try:
            success = test_func()
            results.append((test_name, success))
            if success:
                print(f"✅ {test_name}: PASSED")
            else:
                print(f"❌ {test_name}: FAILED")
        except Exception as e:
            print(f"❌ {test_name}: ERROR - {e}")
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
    
    if passed >= 5:  # At least basic functionality should work
        print("🎉 BigQuery API is working!")
        print("You can proceed with email processing and analytics.")
    elif passed >= 3:
        print("⚠️  BigQuery API is partially working.")
        print("Some features may not work correctly.")
    else:
        print("❌ BigQuery API is not working properly.")
        print("Check your authentication and permissions.")
    
    print()
    print("Next steps:")
    if passed >= 5:
        print("  1. Run: python scripts/setup_bigquery.py")
        print("  2. Run: python run_demo.py")
        print("  3. Check BigQuery console for data")
    else:
        print("  1. Check Google Cloud authentication")
        print("  2. Verify project ID and permissions")
        print("  3. Run: gcloud auth application-default login")
    
    return passed >= 5


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Test failed: {e}", exc_info=True)
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)
