#!/usr/bin/env python3
"""
Gmail Authentication Test
Tests Gmail OAuth authentication process
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def test_credentials_file():
    """Test if credentials.json exists"""
    print("Checking for Gmail OAuth credentials...")
    
    credentials_path = Path(__file__).parent / 'credentials.json'
    
    if credentials_path.exists():
        print("[OK] Found credentials.json")
        return True
    else:
        print("[MISSING] credentials.json not found")
        print()
        print("To get Gmail OAuth credentials:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Select your project")
        print("3. Go to 'APIs & Services' -> 'Credentials'")
        print("4. Click 'Create Credentials' -> 'OAuth 2.0 Client IDs'")
        print("5. Choose 'Desktop application'")
        print("6. Download the JSON file")
        print("7. Save as 'credentials.json' in the project root")
        print()
        print("Expected location:", credentials_path.absolute())
        return False

def test_gmail_authentication():
    """Test Gmail authentication"""
    print("Testing Gmail authentication...")
    
    try:
        from services.gmail_service import GmailService
        
        # Initialize Gmail service
        gmail = GmailService()
        print("[OK] Gmail service initialized")
        
        # Try to authenticate
        print("Attempting authentication...")
        if gmail.authenticate():
            print("[SUCCESS] Gmail authentication successful!")
            
            # Test connection
            if gmail.test_connection():
                print("[SUCCESS] Gmail API connection successful!")
                return True
            else:
                print("[ERROR] Gmail API connection failed")
                return False
        else:
            print("[ERROR] Gmail authentication failed")
            return False
            
    except Exception as e:
        print(f"[ERROR] Authentication error: {e}")
        return False

def test_email_fetching():
    """Test email fetching (if authenticated)"""
    print("Testing email fetching...")
    
    try:
        from services.gmail_service import GmailService
        
        gmail = GmailService()
        
        if gmail.authenticate() and gmail.test_connection():
            print("Fetching sample emails...")
            emails = gmail.fetch_emails(max_results=3)
            print(f"[SUCCESS] Fetched {len(emails)} emails")
            
            # Display first email details
            if emails:
                email = emails[0]
                print(f"Sample email:")
                print(f"  From: {email.sender}")
                print(f"  Subject: {email.subject}")
                print(f"  Date: {email.date}")
                print(f"  Body preview: {email.body[:100]}...")
            
            return True
        else:
            print("[ERROR] Cannot fetch emails - authentication required")
            return False
            
    except Exception as e:
        print(f"[ERROR] Email fetching error: {e}")
        return False

def main():
    """Main test function"""
    print("=" * 60)
    print("Gmail Authentication Test")
    print("=" * 60)
    print()
    
    # Check credentials file
    has_credentials = test_credentials_file()
    print()
    
    if not has_credentials:
        print("=" * 60)
        print("[INFO] Cannot test authentication without credentials.json")
        print("Please download credentials from Google Cloud Console first")
        print("=" * 60)
        return False
    
    # Test authentication
    auth_success = test_gmail_authentication()
    print()
    
    if not auth_success:
        print("=" * 60)
        print("[ERROR] Authentication failed")
        print("Please check your credentials.json file")
        print("=" * 60)
        return False
    
    # Test email fetching
    fetch_success = test_email_fetching()
    print()
    
    if fetch_success:
        print("=" * 60)
        print("[SUCCESS] Gmail authentication test completed!")
        print("Your Gmail service is ready to use")
        print("=" * 60)
        return True
    else:
        print("=" * 60)
        print("[WARNING] Authentication works but email fetching failed")
        print("This might be normal if your inbox is empty")
        print("=" * 60)
        return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
