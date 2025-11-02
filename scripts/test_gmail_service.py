#!/usr/bin/env python3
"""
Test Gmail Service
Demonstrates Gmail service functionality
"""

import sys
import os
from pathlib import Path
import logging

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from services.gmail_service import GmailService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def print_banner():
    """Print test banner"""
    print("=" * 60)
    print("Gmail Service Test - Email AI Platform")
    print("=" * 60)
    print()

def test_authentication():
    """Test Gmail authentication"""
    print("🔐 Testing Gmail authentication...")
    
    gmail = GmailService()
    
    if gmail.authenticate():
        print("✅ Authentication successful!")
        return gmail
    else:
        print("❌ Authentication failed!")
        return None

def test_connection(gmail):
    """Test Gmail API connection"""
    print("🔗 Testing Gmail API connection...")
    
    if gmail.test_connection():
        print("✅ Connection successful!")
        return True
    else:
        print("❌ Connection failed!")
        return False

def test_fetch_emails(gmail, max_emails=5):
    """Test email fetching"""
    print(f"📧 Fetching {max_emails} emails...")
    
    try:
        emails = gmail.fetch_emails(max_results=max_emails)
        print(f"✅ Successfully fetched {len(emails)} emails")
        
        # Display email details
        for i, email in enumerate(emails, 1):
            print(f"\n--- Email {i} ---")
            print(f"ID: {email.message_id}")
            print(f"From: {email.sender}")
            print(f"Subject: {email.subject}")
            print(f"Date: {email.date}")
            print(f"Labels: {', '.join(email.labels)}")
            print(f"Body preview: {email.body[:100]}...")
        
        return emails
    except Exception as e:
        print(f"❌ Error fetching emails: {e}")
        return []

def test_labels(gmail):
    """Test label retrieval"""
    print("🏷️  Testing label retrieval...")
    
    try:
        labels = gmail.get_labels()
        print(f"✅ Found {len(labels)} labels")
        
        # Display some labels
        for label in labels[:5]:  # Show first 5 labels
            print(f"  - {label.get('name', 'Unknown')} (ID: {label.get('id', 'Unknown')})")
        
        return labels
    except Exception as e:
        print(f"❌ Error getting labels: {e}")
        return []

def main():
    """Main test function"""
    print_banner()
    
    # Test authentication
    gmail = test_authentication()
    if not gmail:
        print("\n❌ Cannot proceed without authentication")
        return False
    
    print()
    
    # Test connection
    if not test_connection(gmail):
        print("\n❌ Cannot proceed without connection")
        return False
    
    print()
    
    # Test label retrieval
    test_labels(gmail)
    
    print()
    
    # Test email fetching
    emails = test_fetch_emails(gmail, max_emails=3)
    
    print()
    print("=" * 60)
    if emails:
        print("🎉 Gmail service test completed successfully!")
        print(f"✅ Processed {len(emails)} emails")
    else:
        print("⚠️  Gmail service test completed with warnings")
        print("No emails were fetched (this might be normal if inbox is empty)")
    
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
        logger.error(f"Test failed: {e}", exc_info=True)
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)
