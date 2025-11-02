#!/usr/bin/env python3
"""
Credential Setup Script
Helps configure Gmail service credentials and demo email
"""

import os
import sys
from pathlib import Path

def print_banner():
    """Print setup banner"""
    print("=" * 60)
    print("Gmail Service Credential Setup")
    print("=" * 60)
    print()

def create_env_file():
    """Create .env file with user input"""
    print("📝 Setting up environment variables...")
    
    # Get user input
    project_id = input("Enter your Google Cloud Project ID: ").strip()
    demo_email = input("Enter your demo email address: ").strip()
    
    # Create .env content
    env_content = f"""# Google Cloud Configuration
GOOGLE_CLOUD_PROJECT={project_id}
VERTEX_AI_LOCATION=us-central1
BIGQUERY_DATASET=email_analytics

# Gmail API Configuration
GMAIL_CREDENTIALS=credentials.json

# Integrations (Optional)
SLACK_WEBHOOK_URL=

# Demo Settings
DEMO_EMAIL={demo_email}
"""
    
    # Write .env file
    env_path = Path(__file__).parent.parent / '.env'
    with open(env_path, 'w') as f:
        f.write(env_content)
    
    print(f"✅ Created .env file at {env_path}")
    return True

def check_credentials_file():
    """Check if credentials.json exists"""
    credentials_path = Path(__file__).parent.parent / 'credentials.json'
    
    if credentials_path.exists():
        print(f"✅ Found credentials.json at {credentials_path}")
        return True
    else:
        print(f"❌ credentials.json not found at {credentials_path}")
        print()
        print("To get Gmail OAuth credentials:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Select your project")
        print("3. Go to 'APIs & Services' → 'Credentials'")
        print("4. Click 'Create Credentials' → 'OAuth 2.0 Client IDs'")
        print("5. Choose 'Desktop application'")
        print("6. Download the JSON file")
        print("7. Save as 'credentials.json' in the project root")
        return False

def test_configuration():
    """Test the configuration"""
    print("\n🧪 Testing configuration...")
    
    try:
        # Add src to path
        sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))
        
        from services.gmail_service import GmailService
        
        # Test Gmail service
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
        print(f"❌ Error testing configuration: {e}")
        return False

def main():
    """Main setup function"""
    print_banner()
    
    # Create .env file
    if not create_env_file():
        return False
    
    print()
    
    # Check credentials file
    if not check_credentials_file():
        print("\n⚠️  Please download credentials.json and run this script again")
        return False
    
    print()
    
    # Test configuration
    if test_configuration():
        print("\n🎉 Setup complete! Your Gmail service is ready to use.")
        print("\nNext steps:")
        print("1. Run demo: python test_gmail_demo.py")
        print("2. Run full demo: python run_demo.py")
        return True
    else:
        print("\n❌ Setup incomplete. Please check your credentials.")
        return False

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nSetup interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        sys.exit(1)
