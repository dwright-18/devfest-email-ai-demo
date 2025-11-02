#!/usr/bin/env python3
"""
OAuth 403 Error Fix Guide
Simple guide to fix OAuth 403 errors
"""

def main():
    print("=" * 80)
    print("OAuth 403 Error - Fix Guide")
    print("=" * 80)
    print()
    
    print("ERROR: 403 Forbidden during OAuth authentication")
    print("This means Google is blocking your app access.")
    print()
    
    print("MOST COMMON CAUSES:")
    print("1. OAuth consent screen not configured")
    print("2. Gmail API not enabled")
    print("3. Test users not added")
    print("4. App not in testing mode")
    print()
    
    print("STEP-BY-STEP FIX:")
    print("-" * 50)
    print()
    
    print("STEP 1: Configure OAuth Consent Screen")
    print("1. Go to: https://console.cloud.google.com/")
    print("2. Select project: devfest-demo-473414")
    print("3. Go to: APIs & Services > OAuth consent screen")
    print("4. Choose 'External' user type")
    print("5. Fill in required fields:")
    print("   - App name: Email AI Platform")
    print("   - User support email: devfest.email.demo@gmail.com")
    print("   - Developer contact: devfest.email.demo@gmail.com")
    print("6. Click 'Save and Continue'")
    print("7. Skip scopes, click 'Save and Continue'")
    print("8. Add test users: devfest.email.demo@gmail.com")
    print("9. Click 'Save and Continue'")
    print()
    
    print("STEP 2: Enable Gmail API")
    print("1. Go to: APIs & Services > Library")
    print("2. Search: 'Gmail API'")
    print("3. Click 'Gmail API' > 'Enable'")
    print()
    
    print("STEP 3: Verify App Status")
    print("1. In OAuth consent screen, ensure:")
    print("   - Publishing status: 'Testing' (not 'In production')")
    print("   - Test users include: devfest.email.demo@gmail.com")
    print()
    
    print("STEP 4: Test Authentication")
    print("1. Run: python test_gmail_auth.py")
    print("2. If still 403, wait 5-10 minutes for changes to propagate")
    print("3. Try again")
    print()
    
    print("QUICK CHECKLIST:")
    print("-" * 50)
    print("□ OAuth consent screen configured")
    print("□ Gmail API enabled")
    print("□ Test user added (devfest.email.demo@gmail.com)")
    print("□ App in 'Testing' mode")
    print("□ Waited 5-10 minutes after changes")
    print()
    
    print("If still getting 403 after all steps:")
    print("1. Delete token.json file")
    print("2. Re-run authentication")
    print("3. Check Google Cloud Console for any error messages")

if __name__ == "__main__":
    main()
