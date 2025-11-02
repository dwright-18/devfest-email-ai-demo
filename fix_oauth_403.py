#!/usr/bin/env python3
"""
OAuth 403 Error Resolution Guide
Helps diagnose and fix OAuth 403 errors
"""

import sys
import os
from pathlib import Path

def print_oauth_troubleshooting():
    """Print OAuth 403 troubleshooting steps"""
    print("=" * 80)
    print("OAuth 403 Error - Troubleshooting Guide")
    print("=" * 80)
    print()
    
    print("ERROR: 403 Forbidden - This usually means one of these issues:")
    print()
    
    print("1. OAUTH CONSENT SCREEN NOT CONFIGURED")
    print("-" * 50)
    print("Go to Google Cloud Console:")
    print("1. Navigate to: APIs & Services > OAuth consent screen")
    print("2. Choose 'External' user type")
    print("3. Fill in required fields:")
    print("   - App name: Email AI Platform")
    print("   - User support email: devfest.email.demo@gmail.com")
    print("   - Developer contact: devfest.email.demo@gmail.com")
    print("4. Click 'Save and Continue'")
    print("5. Skip scopes for now, click 'Save and Continue'")
    print("6. Add test users: devfest.email.demo@gmail.com")
    print("7. Click 'Save and Continue'")
    print()
    
    print("2. GMAIL API NOT ENABLED")
    print("-" * 50)
    print("Go to Google Cloud Console:")
    print("1. Navigate to: APIs & Services > Library")
    print("2. Search for 'Gmail API'")
    print("3. Click on 'Gmail API'")
    print("4. Click 'Enable'")
    print()
    
    print("3. TEST USERS NOT ADDED")
    print("-" * 50)
    print("In OAuth consent screen:")
    print("1. Go to 'Test users' section")
    print("2. Click 'Add Users'")
    print("3. Add: devfest.email.demo@gmail.com")
    print("4. Click 'Save'")
    print()
    
    print("4. APP VERIFICATION STATUS")
    print("-" * 50)
    print("For testing purposes:")
    print("1. In OAuth consent screen, set 'Publishing status' to 'Testing'")
    print("2. Add your email as a test user")
    print("3. This allows you to use the app without verification")
    print()

def check_current_setup():
    """Check current OAuth setup"""
    print("=" * 80)
    print("Current Setup Check")
    print("=" * 80)
    print()
    
    # Check credentials file
    creds_path = Path(__file__).parent / 'credentials.json'
    if creds_path.exists():
        print("✓ credentials.json exists")
        
        try:
            import json
            with open(creds_path, 'r') as f:
                data = json.load(f)
            
            if 'installed' in data:
                client_id = data['installed'].get('client_id', '')
                project_id = data['installed'].get('project_id', '')
                
                print(f"✓ Client ID: {client_id}")
                print(f"✓ Project ID: {project_id}")
                
                # Check if it's a valid Google OAuth client ID
                if 'apps.googleusercontent.com' in client_id:
                    print("✓ Valid Google OAuth client ID format")
                else:
                    print("✗ Invalid client ID format")
                    
        except Exception as e:
            print(f"✗ Error reading credentials: {e}")
    else:
        print("✗ credentials.json not found")
    
    print()
    
    # Check environment
    env_path = Path(__file__).parent / '.env'
    if env_path.exists():
        print("✓ .env file exists")
    else:
        print("✗ .env file not found")

def provide_solution_steps():
    """Provide step-by-step solution"""
    print("=" * 80)
    print("STEP-BY-STEP SOLUTION")
    print("=" * 80)
    print()
    
    print("STEP 1: Configure OAuth Consent Screen")
    print("-" * 40)
    print("1. Go to: https://console.cloud.google.com/")
    print("2. Select your project: devfest-demo-473414")
    print("3. Go to: APIs & Services > OAuth consent screen")
    print("4. Choose 'External' and click 'Create'")
    print("5. Fill in:")
    print("   - App name: Email AI Platform")
    print("   - User support email: devfest.email.demo@gmail.com")
    print("   - Developer contact: devfest.email.demo@gmail.com")
    print("6. Click 'Save and Continue'")
    print("7. Skip scopes, click 'Save and Continue'")
    print("8. Add test users: devfest.email.demo@gmail.com")
    print("9. Click 'Save and Continue'")
    print()
    
    print("STEP 2: Enable Gmail API")
    print("-" * 40)
    print("1. Go to: APIs & Services > Library")
    print("2. Search: 'Gmail API'")
    print("3. Click 'Gmail API' > 'Enable'")
    print()
    
    print("STEP 3: Test Authentication")
    print("-" * 40)
    print("1. Run: python test_gmail_auth.py")
    print("2. If still 403, check OAuth consent screen status")
    print("3. Ensure app is in 'Testing' mode, not 'In production'")
    print()

def main():
    """Main function"""
    print_oauth_troubleshooting()
    check_current_setup()
    provide_solution_steps()
    
    print("=" * 80)
    print("QUICK FIX SUMMARY")
    print("=" * 80)
    print("The 403 error is most likely due to:")
    print("1. OAuth consent screen not configured")
    print("2. Gmail API not enabled")
    print("3. Test users not added")
    print()
    print("Follow the steps above to resolve the issue.")
    print("After fixing, run: python test_gmail_auth.py")

if __name__ == "__main__":
    main()
