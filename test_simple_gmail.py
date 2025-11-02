#!/usr/bin/env python3
"""
Simple Gmail Service Test
Tests Gmail service without environment file dependencies
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def test_gmail_imports():
    """Test if Gmail service can be imported"""
    print("Testing Gmail service imports...")
    
    try:
        from services.gmail_service import GmailService
        print("✅ GmailService imported successfully")
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False

def test_gmail_initialization():
    """Test Gmail service initialization"""
    print("Testing Gmail service initialization...")
    
    try:
        from services.gmail_service import GmailService
        
        # Initialize with default settings
        gmail = GmailService()
        print("✅ Gmail service initialized")
        
        # Check if service is ready
        print(f"Service ready: {gmail.is_authenticated()}")
        return True
        
    except Exception as e:
        print(f"❌ Initialization failed: {e}")
        return False

def test_configuration():
    """Test configuration loading"""
    print("Testing configuration...")
    
    try:
        # Test demo email from settings
        from config.settings import Config
        print(f"Demo email: {Config.DEMO_EMAIL}")
        print(f"Gmail scopes: {Config.GMAIL_SCOPES}")
        print("✅ Configuration loaded successfully")
        return True
        
    except Exception as e:
        print(f"❌ Configuration failed: {e}")
        return False

def main():
    """Main test function"""
    print("=" * 60)
    print("Simple Gmail Service Test")
    print("=" * 60)
    print()
    
    # Test imports
    if not test_gmail_imports():
        return False
    
    print()
    
    # Test initialization
    if not test_gmail_initialization():
        return False
    
    print()
    
    # Test configuration
    if not test_configuration():
        return False
    
    print()
    print("=" * 60)
    print("✅ Basic Gmail service test passed!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("1. Download credentials.json from Google Cloud Console")
    print("2. Run: python scripts/gmail_oauth_setup.py")
    print("3. Test full functionality: python test_gmail_demo.py")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
