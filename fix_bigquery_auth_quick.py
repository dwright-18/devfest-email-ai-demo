#!/usr/bin/env python3
"""
Quick BigQuery Authentication Fix
Diagnoses and fixes the authentication issues shown in terminal errors
"""

import sys
import os
import subprocess
from pathlib import Path

def check_gcloud_adc():
    """Check if gcloud Application Default Credentials are set up"""
    print("🔍 Checking gcloud Application Default Credentials...")
    
    try:
        result = subprocess.run(
            ['gcloud', 'auth', 'application-default', 'print-access-token'],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0 and result.stdout.strip():
            print("✅ Application Default Credentials are set up")
            print(f"   Token preview: {result.stdout.strip()[:20]}...")
            return True
        else:
            print("❌ Application Default Credentials not found or expired")
            return False
    except FileNotFoundError:
        print("❌ gcloud CLI not found")
        print("   Install: https://cloud.google.com/sdk/docs/install")
        return False
    except Exception as e:
        print(f"❌ Error checking ADC: {e}")
        return False

def fix_gcloud_adc():
    """Set up Application Default Credentials"""
    print("\n🔧 Setting up Application Default Credentials...")
    print("   This will open a browser for authentication...")
    
    try:
        result = subprocess.run(
            ['gcloud', 'auth', 'application-default', 'login'],
            timeout=300  # 5 minutes for browser auth
        )
        
        if result.returncode == 0:
            print("✅ Application Default Credentials set up successfully")
            return True
        else:
            print("❌ Failed to set up Application Default Credentials")
            return False
    except Exception as e:
        print(f"❌ Error setting up ADC: {e}")
        return False

def check_credentials_conflict():
    """Check if credentials.json is causing conflicts"""
    print("\n🔍 Checking for credentials.json conflict...")
    
    cred_file = Path('credentials.json')
    if not cred_file.exists():
        print("ℹ️  No credentials.json found (this is OK)")
        return False
    
    try:
        import json
        with open(cred_file, 'r') as f:
            cred_data = json.load(f)
        
        cred_type = cred_data.get('type', 'unknown')
        has_installed = 'installed' in cred_data
        
        if has_installed or cred_type != 'service_account':
            print(f"⚠️  Found credentials.json (type: {cred_type}, OAuth: {has_installed})")
            print("   This is for Gmail OAuth, not BigQuery")
            print("   It may interfere with BigQuery authentication")
            return True
        else:
            print(f"✅ credentials.json is a service account (type: {cred_type})")
            return False
    except Exception as e:
        print(f"⚠️  Could not read credentials.json: {e}")
        return True

def suggest_fix():
    """Suggest the appropriate fix"""
    print("\n" + "=" * 80)
    print("RECOMMENDED FIX")
    print("=" * 80)
    
    print("\nSince other BigQuery tests pass but the service test fails,")
    print("the issue is that BigQueryService initialization is encountering")
    print("the credentials.json conflict.")
    print("\n💡 Solution: Ensure Application Default Credentials are properly set up")
    print("\nRun this command:")
    print("  gcloud auth application-default login")
    print("\nThis will:")
    print("  1. Open a browser for authentication")
    print("  2. Store credentials separately from credentials.json")
    print("  3. Allow BigQuery to authenticate without using credentials.json")
    
    print("\nAlternative: Set GOOGLE_APPLICATION_CREDENTIALS environment variable")
    print("  Windows PowerShell:")
    print("    $env:GOOGLE_APPLICATION_CREDENTIALS=''")
    print("    python test_bigquery_connection.py")
    
    print("\nAfter fixing, run:")
    print("  python test_bigquery_connection.py")

def main():
    """Main diagnostic function"""
    print("=" * 80)
    print("BigQuery Authentication Quick Fix")
    print("=" * 80)
    print()
    
    # Check ADC
    has_adc = check_gcloud_adc()
    
    # Check credentials conflict
    has_conflict = check_credentials_conflict()
    
    # Summary
    print("\n" + "=" * 80)
    print("DIAGNOSIS")
    print("=" * 80)
    
    if has_adc:
        print("✅ Application Default Credentials: SET UP")
    else:
        print("❌ Application Default Credentials: NOT SET UP")
    
    if has_conflict:
        print("⚠️  credentials.json: EXISTS (may cause conflict)")
    else:
        print("✅ credentials.json: NO CONFLICT")
    
    print()
    
    # Provide solution
    if not has_adc:
        print("🔧 FIX NEEDED: Set up Application Default Credentials")
        print()
        response = input("Would you like to run 'gcloud auth application-default login' now? (y/n): ")
        if response.lower() == 'y':
            fix_gcloud_adc()
        else:
            suggest_fix()
    elif has_conflict:
        print("⚠️  WARNING: credentials.json may interfere")
        suggest_fix()
    else:
        print("✅ Authentication should be working")
        print("   If service test still fails, check the test output for specific errors")
    
    print("\n" + "=" * 80)
    print("Next Steps")
    print("=" * 80)
    print("1. If you set up ADC, run: python test_bigquery_connection.py")
    print("2. Check the 'Our BigQuery Service' test result")
    print("3. If it still fails, check the detailed error messages")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

