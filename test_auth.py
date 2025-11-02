#!/usr/bin/env python3
"""
Authentication Test
Quick test to verify Google Cloud authentication is working
"""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def test_environment():
    """Test environment variables"""
    print("🌍 Testing environment variables...")
    
    project_id = os.getenv('GOOGLE_CLOUD_PROJECT')
    if project_id:
        print(f"✅ GOOGLE_CLOUD_PROJECT = {project_id}")
    else:
        print("⚠️  GOOGLE_CLOUD_PROJECT not set")
        print("💡 Set it with: export GOOGLE_CLOUD_PROJECT=devfest-demo-473414")
    
    return project_id


def test_google_auth():
    """Test Google Cloud authentication"""
    print("\n🔐 Testing Google Cloud authentication...")
    
    try:
        from google.auth import default
        from google.auth.exceptions import DefaultCredentialsError
        
        credentials, project = default()
        print(f"✅ Authentication successful!")
        print(f"  📊 Project: {project}")
        print(f"  🔑 Credentials type: {type(credentials).__name__}")
        
        return True, project
        
    except DefaultCredentialsError as e:
        print(f"❌ Authentication failed: {e}")
        print("💡 Run: gcloud auth application-default login")
        return False, None
    except Exception as e:
        print(f"❌ Authentication error: {e}")
        return False, None


def test_bigquery_auth():
    """Test BigQuery-specific authentication"""
    print("\n📊 Testing BigQuery authentication...")
    
    try:
        from google.cloud import bigquery
        
        # Try to create a client
        client = bigquery.Client()
        print("✅ BigQuery client created successfully")
        
        # Try to get project info
        project = client.project
        print(f"  📊 Project: {project}")
        
        return True, project
        
    except Exception as e:
        print(f"❌ BigQuery authentication failed: {e}")
        return False, None


def test_gmail_auth():
    """Test Gmail API authentication"""
    print("\n📧 Testing Gmail API authentication...")
    
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        
        print("✅ Gmail API libraries imported successfully")
        
        # Check for credentials file
        credentials_file = "credentials.json"
        if os.path.exists(credentials_file):
            print(f"✅ Credentials file found: {credentials_file}")
        else:
            print(f"⚠️  Credentials file not found: {credentials_file}")
            print("💡 Download OAuth credentials from Google Cloud Console")
        
        return True
        
    except ImportError as e:
        print(f"❌ Gmail API import failed: {e}")
        print("💡 Install: pip install google-auth-oauthlib google-api-python-client")
        return False
    except Exception as e:
        print(f"❌ Gmail API test failed: {e}")
        return False


def main():
    """Main test function"""
    print("=" * 60)
    print("Google Cloud Authentication Test")
    print("=" * 60)
    print()
    
    # Test environment
    project_id = test_environment()
    print()
    
    # Test Google auth
    auth_success, auth_project = test_google_auth()
    print()
    
    # Test BigQuery auth
    bq_success, bq_project = test_bigquery_auth()
    print()
    
    # Test Gmail auth
    gmail_success = test_gmail_auth()
    print()
    
    # Summary
    print("=" * 60)
    print("AUTHENTICATION SUMMARY")
    print("=" * 60)
    
    print(f"Environment: {'✅' if project_id else '⚠️'}")
    print(f"Google Auth: {'✅' if auth_success else '❌'}")
    print(f"BigQuery Auth: {'✅' if bq_success else '❌'}")
    print(f"Gmail Auth: {'✅' if gmail_success else '❌'}")
    
    print()
    
    if auth_success and bq_success:
        print("🎉 Authentication is working!")
        print("You can proceed with BigQuery setup and email processing.")
        
        if project_id:
            print(f"\nNext steps:")
            print(f"1. Run: python test_bigquery_connection.py")
            print(f"2. Run: python scripts/setup_bigquery.py")
            print(f"3. Run: python run_demo.py")
        else:
            print(f"\nSet your project ID:")
            print(f"export GOOGLE_CLOUD_PROJECT=devfest-demo-473414")
    else:
        print("❌ Authentication issues detected.")
        print("\nTroubleshooting:")
        if not auth_success:
            print("• Run: gcloud auth application-default login")
        if not bq_success:
            print("• Check BigQuery API is enabled")
            print("• Verify project permissions")
        if not gmail_success:
            print("• Install Gmail API dependencies")
            print("• Download OAuth credentials")
    
    return auth_success and bq_success


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)
