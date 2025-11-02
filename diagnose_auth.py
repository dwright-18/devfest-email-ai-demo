#!/usr/bin/env python3
"""
Gmail Authentication Diagnostic Tool
Helps diagnose authentication issues
"""

import sys
import os
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def check_environment():
    """Check environment variables"""
    print("=== Environment Variables ===")
    
    # Check .env file
    env_path = Path(__file__).parent / '.env'
    if env_path.exists():
        print("[OK] .env file exists")
        with open(env_path, 'r') as f:
            content = f.read()
            print("Content:")
            print(content)
    else:
        print("[MISSING] .env file not found")
    
    print()
    
    # Check environment variables
    gmail_creds = os.getenv('GMAIL_CREDENTIALS')
    print(f"GMAIL_CREDENTIALS: {gmail_creds}")
    
    return gmail_creds is not None

def check_credentials_file():
    """Check credentials.json file"""
    print("=== Credentials File ===")
    
    creds_path = Path(__file__).parent / 'credentials.json'
    
    if not creds_path.exists():
        print("[MISSING] credentials.json not found")
        return False
    
    print(f"[OK] credentials.json exists at {creds_path}")
    print(f"File size: {creds_path.stat().st_size} bytes")
    
    # Try to read the file
    try:
        with open(creds_path, 'r', encoding='utf-8') as f:
            content = f.read()
            print("[OK] File readable with UTF-8 encoding")
            
            # Try to parse JSON
            try:
                data = json.loads(content)
                print("[OK] Valid JSON format")
                print(f"Keys: {list(data.keys())}")
                
                if 'installed' in data:
                    installed = data['installed']
                    print(f"Client ID: {installed.get('client_id', 'Missing')}")
                    print(f"Project ID: {installed.get('project_id', 'Missing')}")
                    return True
                else:
                    print("[ERROR] Missing 'installed' key in JSON")
                    return False
                    
            except json.JSONDecodeError as e:
                print(f"[ERROR] Invalid JSON: {e}")
                return False
                
    except UnicodeDecodeError as e:
        print(f"[ERROR] Encoding issue: {e}")
        print("The file may be corrupted or in wrong encoding")
        return False
    except Exception as e:
        print(f"[ERROR] Cannot read file: {e}")
        return False

def check_config():
    """Check configuration loading"""
    print("=== Configuration ===")
    
    try:
        # Add config to path
        sys.path.insert(0, str(Path(__file__).parent / 'config'))
        from settings import Config
        
        print(f"GMAIL_CREDENTIALS_FILE: {Config.GMAIL_CREDENTIALS_FILE}")
        print(f"DEMO_EMAIL: {Config.DEMO_EMAIL}")
        print(f"GMAIL_SCOPES: {Config.GMAIL_SCOPES}")
        
        return Config.GMAIL_CREDENTIALS_FILE is not None
        
    except Exception as e:
        print(f"[ERROR] Configuration error: {e}")
        return False

def test_gmail_service_init():
    """Test Gmail service initialization"""
    print("=== Gmail Service Initialization ===")
    
    try:
        from services.gmail_service import GmailService
        
        # Initialize service
        gmail = GmailService()
        print(f"[OK] Gmail service initialized")
        print(f"Credentials file: {gmail.credentials_file}")
        print(f"Token file: {gmail.token_file}")
        
        # Check if credentials file exists
        if gmail.credentials_file and os.path.exists(gmail.credentials_file):
            print(f"[OK] Credentials file exists: {gmail.credentials_file}")
            return True
        else:
            print(f"[ERROR] Credentials file not found: {gmail.credentials_file}")
            return False
            
    except Exception as e:
        print(f"[ERROR] Gmail service error: {e}")
        return False

def main():
    """Main diagnostic function"""
    print("=" * 60)
    print("Gmail Authentication Diagnostic Tool")
    print("=" * 60)
    print()
    
    # Check environment
    env_ok = check_environment()
    print()
    
    # Check credentials file
    creds_ok = check_credentials_file()
    print()
    
    # Check configuration
    config_ok = check_config()
    print()
    
    # Test Gmail service
    service_ok = test_gmail_service_init()
    print()
    
    # Summary
    print("=" * 60)
    print("DIAGNOSTIC SUMMARY")
    print("=" * 60)
    print(f"Environment: {'OK' if env_ok else 'FAILED'}")
    print(f"Credentials: {'OK' if creds_ok else 'FAILED'}")
    print(f"Configuration: {'OK' if config_ok else 'FAILED'}")
    print(f"Gmail Service: {'OK' if service_ok else 'FAILED'}")
    print()
    
    if all([env_ok, creds_ok, config_ok, service_ok]):
        print("[SUCCESS] All checks passed! Authentication should work.")
    else:
        print("[ISSUES FOUND] See details above for specific problems.")
        print()
        print("Common solutions:")
        print("1. Create .env file with: GMAIL_CREDENTIALS=credentials.json")
        print("2. Download proper credentials.json from Google Cloud Console")
        print("3. Ensure credentials.json is valid JSON with 'installed' key")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[ERROR] Diagnostic failed: {e}")
        import traceback
        traceback.print_exc()
