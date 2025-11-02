#!/usr/bin/env python3
"""
Gmail OAuth Setup Script
Helps users set up Gmail API authentication
"""

import os
import sys
import json
from pathlib import Path

def print_banner():
    """Print setup banner"""
    print("=" * 60)
    print("Gmail OAuth Setup - Email AI Platform")
    print("=" * 60)
    print()

def check_credentials_file():
    """Check if credentials file exists"""
    credentials_file = os.getenv('GMAIL_CREDENTIALS', 'credentials.json')
    
    if not os.path.exists(credentials_file):
        print("❌ Gmail credentials file not found!")
        print()
        print("To set up Gmail OAuth:")
        print("1. Go to Google Cloud Console: https://console.cloud.google.com/")
        print("2. Create a new project or select existing one")
        print("3. Enable Gmail API")
        print("4. Go to 'Credentials' → 'Create Credentials' → 'OAuth 2.0 Client IDs'")
        print("5. Choose 'Desktop application'")
        print("6. Download the JSON file and save as 'credentials.json'")
        print()
        print(f"Expected file: {os.path.abspath(credentials_file)}")
        return False
    
    print(f"✅ Found credentials file: {credentials_file}")
    return True

def validate_credentials():
    """Validate credentials file format"""
    credentials_file = os.getenv('GMAIL_CREDENTIALS', 'credentials.json')
    
    try:
        with open(credentials_file, 'r') as f:
            creds = json.load(f)
        
        required_fields = ['installed', 'client_id', 'client_secret']
        if 'installed' in creds:
            installed = creds['installed']
            for field in required_fields:
                if field not in installed:
                    print(f"❌ Missing field in credentials: {field}")
                    return False
        
        print("✅ Credentials file format is valid")
        return True
        
    except json.JSONDecodeError:
        print("❌ Invalid JSON in credentials file")
        return False
    except Exception as e:
        print(f"❌ Error reading credentials: {e}")
        return False

def test_gmail_connection():
    """Test Gmail API connection"""
    try:
        # Add src to path
        sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))
        
        from services.gmail_service import GmailService
        
        print("🔐 Testing Gmail connection...")
        gmail = GmailService()
        
        if gmail.authenticate():
            print("✅ Gmail authentication successful!")
            
            if gmail.test_connection():
                print("✅ Gmail API connection successful!")
                return True
            else:
                print("❌ Gmail API connection failed")
                return False
        else:
            print("❌ Gmail authentication failed")
            return False
            
    except Exception as e:
        print(f"❌ Error testing Gmail connection: {e}")
        return False

def main():
    """Main setup function"""
    print_banner()
    
    # Check credentials file
    if not check_credentials_file():
        return False
    
    # Validate credentials
    if not validate_credentials():
        return False
    
    # Test connection
    if not test_gmail_connection():
        print()
        print("Troubleshooting tips:")
        print("1. Make sure you have internet connection")
        print("2. Check that Gmail API is enabled in Google Cloud Console")
        print("3. Verify the credentials file is correct")
        print("4. Try deleting token.json and running again")
        return False
    
    print()
    print("🎉 Gmail OAuth setup complete!")
    print("You can now run the email AI platform.")
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
