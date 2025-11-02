#!/usr/bin/env python3
"""
Quick BigQuery Test
Fast test to check if BigQuery is working
"""

import os
import sys

def quick_test():
    """Quick BigQuery test"""
    print("🚀 Quick BigQuery Test")
    print("=" * 40)
    
    # Test 1: Check project ID
    project_id = os.getenv('GOOGLE_CLOUD_PROJECT')
    if project_id:
        print(f"✅ Project ID: {project_id}")
    else:
        print("⚠️  Project ID not set")
        project_id = "devfest-demo-473414"
        print(f"💡 Using default: {project_id}")
    
    # Test 2: Import BigQuery
    try:
        from google.cloud import bigquery
        print("✅ BigQuery library imported")
    except ImportError as e:
        print(f"❌ BigQuery import failed: {e}")
        print("💡 Run: pip install google-cloud-bigquery")
        return False
    
    # Test 3: Create client
    try:
        client = bigquery.Client(project=project_id)
        print("✅ BigQuery client created")
    except Exception as e:
        print(f"❌ Client creation failed: {e}")
        print("💡 Check authentication: gcloud auth application-default login")
        return False
    
    # Test 4: Test connection
    try:
        datasets = list(client.list_datasets())
        print(f"✅ Connection successful! Found {len(datasets)} datasets")
        return True
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False


if __name__ == "__main__":
    success = quick_test()
    
    if success:
        print("\n🎉 BigQuery is working!")
        print("You can now run:")
        print("  python scripts/setup_bigquery.py")
        print("  python run_demo.py")
    else:
        print("\n❌ BigQuery is not working")
        print("Check authentication and permissions")
    
    sys.exit(0 if success else 1)
