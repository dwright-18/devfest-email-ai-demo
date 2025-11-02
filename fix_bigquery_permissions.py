#!/usr/bin/env python3
"""
BigQuery Permissions Fix Script
Diagnoses and provides solutions for BigQuery authentication and permission issues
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


def check_authentication():
    """Check authentication status"""
    print("\n" + "=" * 80)
    print("STEP 1: Checking Authentication")
    print("=" * 80)
    
    # Check for Application Default Credentials
    try:
        from google.auth import default as auth_default
        from google.auth.exceptions import DefaultCredentialsError
        
        try:
            credentials, project = auth_default()
            print(f"✅ Application Default Credentials found")
            print(f"   Project: {project or 'Not specified'}")
            print(f"   Credentials type: {type(credentials).__name__}")
            return True, credentials, project
        except DefaultCredentialsError as e:
            print(f"❌ Application Default Credentials not found: {e}")
            return False, None, None
    except ImportError:
        print("❌ Google auth library not installed")
        print("   Run: pip install google-auth")
        return False, None, None


def check_credentials_json_conflict():
    """Check if credentials.json is causing conflicts"""
    print("\n" + "=" * 80)
    print("STEP 2: Checking credentials.json")
    print("=" * 80)
    
    cred_file = Path('credentials.json')
    if cred_file.exists():
        try:
            import json
            with open(cred_file, 'r') as f:
                cred_data = json.load(f)
            
            cred_type = cred_data.get('type') or 'unknown'
            has_installed = 'installed' in cred_data
            has_service_account = 'type' in cred_data and cred_data.get('type') == 'service_account'
            
            print(f"📄 Found credentials.json")
            print(f"   Type: {cred_type}")
            
            if has_installed:
                print("⚠️  This is an OAuth client credentials file (for Gmail)")
                print("   It cannot be used for BigQuery authentication")
                print("   This may be causing conflicts")
                return True  # Conflict detected
            elif has_service_account:
                print("✅ This is a service account file")
                print("   You should set GOOGLE_APPLICATION_CREDENTIALS to point to it")
                return False
            else:
                print("⚠️  Unknown credentials format")
                return True
        except Exception as e:
            print(f"⚠️  Could not read credentials.json: {e}")
            return True
    else:
        print("ℹ️  No credentials.json found (this is OK)")
        return False


def check_bigquery_permissions(credentials, project_id):
    """Check BigQuery permissions"""
    print("\n" + "=" * 80)
    print("STEP 3: Checking BigQuery Permissions")
    print("=" * 80)
    
    if not credentials or not project_id:
        print("❌ Cannot check permissions without authentication")
        return False
    
    try:
        from google.cloud import bigquery
        
        client = bigquery.Client(credentials=credentials, project=project_id)
        
        # Test 1: List datasets
        print("🔍 Testing: List datasets...")
        try:
            datasets = list(client.list_datasets(max_results=1))
            print("✅ Permission: bigquery.datasets.list - GRANTED")
        except Exception as e:
            print(f"❌ Permission: bigquery.datasets.list - DENIED")
            print(f"   Error: {e}")
            return False
        
        # Test 2: Query execution
        print("🔍 Testing: Execute query...")
        try:
            query_job = client.query("SELECT 1 as test", job_config=None)
            result = query_job.result()
            next(result)  # Consume result
            print("✅ Permission: bigquery.jobs.create - GRANTED")
        except Exception as e:
            print(f"❌ Permission: bigquery.jobs.create - DENIED")
            print(f"   Error: {e}")
            return False
        
        # Test 3: Try to get/create dataset
        print("🔍 Testing: Dataset access...")
        try:
            dataset_ref = client.dataset("email_analytics")
            dataset = client.get_dataset(dataset_ref)
            print(f"✅ Dataset 'email_analytics' exists and is accessible")
        except Exception as e:
            if "Not found" in str(e):
                print("⚠️  Dataset 'email_analytics' does not exist")
                print("   This is OK - it will be created automatically")
            else:
                print(f"⚠️  Dataset access issue: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Permission check failed: {e}")
        return False


def provide_solutions(has_auth, has_conflict, project_id):
    """Provide solutions based on diagnostics"""
    print("\n" + "=" * 80)
    print("SOLUTIONS")
    print("=" * 80)
    
    solutions = []
    
    if not has_auth:
        print("\n🔧 SOLUTION 1: Set up Application Default Credentials")
        print("-" * 80)
        print("Run this command:")
        print()
        print("  gcloud auth application-default login")
        print()
        print("This will:")
        print("  - Authenticate using your Google account")
        print("  - Store credentials for use by Google Cloud libraries")
        print("  - Work automatically with BigQuery")
        solutions.append("Run: gcloud auth application-default login")
    
    if has_conflict:
        print("\n🔧 SOLUTION 2: Resolve credentials.json conflict")
        print("-" * 80)
        print("Option A: Rename OAuth credentials (Recommended)")
        print("  mv credentials.json gmail-oauth-credentials.json")
        print()
        print("Option B: Set GOOGLE_APPLICATION_CREDENTIALS explicitly")
        print("  # Windows PowerShell:")
        print("  $env:GOOGLE_APPLICATION_CREDENTIALS='C:\\path\\to\\service-account.json'")
        print()
        print("  # Linux/Mac:")
        print("  export GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json")
        solutions.append("Resolve credentials.json conflict")
    
    print("\n🔧 SOLUTION 3: Grant BigQuery Permissions")
    print("-" * 80)
    print("If you're using Application Default Credentials (from gcloud login),")
    print("ensure your Google account has these roles in the project:")
    print()
    print("Required roles:")
    print("  - BigQuery Data Editor")
    print("  - BigQuery Job User")
    print()
    print("To grant permissions:")
    print(f"  1. Go to: https://console.cloud.google.com/iam-admin/iam?project={project_id}")
    print("  2. Find your user account")
    print("  3. Click 'Edit' and add the roles above")
    print()
    print("Or use gcloud command:")
    print(f"  gcloud projects add-iam-policy-binding {project_id} \\")
    print("    --member='user:YOUR_EMAIL@example.com' \\")
    print("    --role='roles/bigquery.dataEditor'")
    print()
    print(f"  gcloud projects add-iam-policy-binding {project_id} \\")
    print("    --member='user:YOUR_EMAIL@example.com' \\")
    print("    --role='roles/bigquery.jobUser'")
    solutions.append("Grant BigQuery roles to your account")
    
    print("\n🔧 SOLUTION 4: Use Service Account (For Production)")
    print("-" * 80)
    print("1. Create service account:")
    print(f"   https://console.cloud.google.com/iam-admin/serviceaccounts?project={project_id}")
    print()
    print("2. Grant roles:")
    print("   - BigQuery Data Editor")
    print("   - BigQuery Job User")
    print()
    print("3. Create and download JSON key")
    print()
    print("4. Set environment variable:")
    print("   Windows PowerShell: $env:GOOGLE_APPLICATION_CREDENTIALS='path\\to\\key.json'")
    print("   Linux/Mac: export GOOGLE_APPLICATION_CREDENTIALS=/path/to/key.json")
    solutions.append("Set up service account for production")
    
    return solutions


def main():
    """Main diagnostic function"""
    print("=" * 80)
    print("BigQuery Permissions Diagnostic Tool")
    print("=" * 80)
    
    # Get project ID
    project_id = os.getenv('GOOGLE_CLOUD_PROJECT') or 'devfest-demo-473414'
    print(f"\n📊 Project ID: {project_id}")
    
    # Run diagnostics
    has_auth, credentials, auth_project = check_authentication()
    has_conflict = check_credentials_json_conflict()
    
    # Use project from auth or provided
    final_project_id = auth_project or project_id
    
    has_permissions = False
    if has_auth:
        has_permissions = check_bigquery_permissions(credentials, final_project_id)
    
    # Provide solutions
    solutions = provide_solutions(has_auth, has_conflict, final_project_id)
    
    # Summary
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    
    status = []
    status.append(f"Authentication: {'✅ OK' if has_auth else '❌ NOT SET UP'}")
    status.append(f"Credentials conflict: {'⚠️  YES' if has_conflict else '✅ NO'}")
    status.append(f"BigQuery permissions: {'✅ OK' if has_permissions else '❌ ISSUE'}")
    
    for s in status:
        print(f"  {s}")
    
    print()
    if has_auth and not has_conflict and has_permissions:
        print("🎉 All checks passed! BigQuery should work correctly.")
        print("\nNext steps:")
        print("  1. Run: python test_bigquery_connection.py")
        print("  2. Run: python scripts/setup_bigquery.py")
    else:
        print("⚠️  Issues detected. Please follow the solutions above.")
        print("\nQuick fix:")
        if not has_auth:
            print("  1. Run: gcloud auth application-default login")
        if has_conflict:
            print("  2. Rename credentials.json or set GOOGLE_APPLICATION_CREDENTIALS")
        if not has_permissions:
            print("  3. Grant BigQuery roles to your account (see Solution 3 above)")
    
    return has_auth and not has_conflict and has_permissions


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nDiagnostic interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Diagnostic failed: {e}", exc_info=True)
        print(f"\n❌ Diagnostic failed: {e}")
        sys.exit(1)

