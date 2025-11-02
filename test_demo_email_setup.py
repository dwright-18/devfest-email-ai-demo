#!/usr/bin/env python3
"""
Test Demo Email Setup
Verifies that the system is configured to monitor devfest.email.demo@gmail.com
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def test_demo_email_config():
    """Test if demo email is correctly configured"""
    print("Testing Demo Email Configuration...")
    print("=" * 50)
    
    try:
        from src.config.settings import Config
        
        print(f"DEMO_EMAIL from config: {Config.DEMO_EMAIL}")
        print(f"Expected: devfest.email.demo@gmail.com")
        
        if Config.DEMO_EMAIL == 'devfest.email.demo@gmail.com':
            print("[✓] Demo email correctly configured!")
            return True
        else:
            print("[✗] Demo email not configured correctly!")
            return False
            
    except Exception as e:
        print(f"[ERROR] Configuration error: {e}")
        return False

def test_gmail_service():
    """Test Gmail service and show which account it's accessing"""
    print("\nTesting Gmail Service...")
    print("=" * 50)
    
    try:
        from services.gmail_service import GmailService
        
        gmail = GmailService()
        
        if gmail.authenticate():
            print("[✓] Gmail authentication successful!")
            
            # Try to get profile info to see which account we're accessing
            try:
                profile = gmail.service.users().getProfile(userId='me').execute()
                email_address = profile.get('emailAddress', 'Unknown')
                print(f"Currently monitoring: {email_address}")
                
                if email_address == 'devfest.email.demo@gmail.com':
                    print("[✓] Correctly monitoring demo email account!")
                    return True
                else:
                    print(f"[⚠] Currently monitoring {email_address} instead of devfest.email.demo@gmail.com")
                    print("You may need to re-authenticate with the demo account.")
                    return False
                    
            except Exception as e:
                print(f"[ERROR] Could not get profile: {e}")
                return False
        else:
            print("[✗] Gmail authentication failed!")
            return False
            
    except Exception as e:
        print(f"[ERROR] Gmail service error: {e}")
        return False

def show_instructions():
    """Show instructions for switching to demo email account"""
    print("\nInstructions for Switching to Demo Email Account:")
    print("=" * 60)
    print("1. Delete the current token file:")
    print("   rm token.json")
    print()
    print("2. Run the authentication again:")
    print("   python test_gmail_auth.py")
    print()
    print("3. When prompted, make sure to:")
    print("   - Select 'devfest.email.demo@gmail.com' account")
    print("   - Grant permissions for Gmail access")
    print()
    print("4. Verify the setup:")
    print("   python test_demo_email_setup.py")

def main():
    """Main test function"""
    print("Demo Email Setup Test")
    print("=" * 60)
    
    config_ok = test_demo_email_config()
    gmail_ok = test_gmail_service()
    
    print("\n" + "=" * 60)
    if config_ok and gmail_ok:
        print("[SUCCESS] Demo email setup is correct!")
        print("The system is monitoring devfest.email.demo@gmail.com")
    else:
        print("[ATTENTION] Demo email setup needs adjustment")
        show_instructions()
    
    print("=" * 60)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
