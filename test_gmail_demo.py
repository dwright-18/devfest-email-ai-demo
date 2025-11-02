#!/usr/bin/env python3
"""
Gmail Service Demo
Simple demonstration of the Gmail service functionality
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from services.gmail_service import GmailService
from processor import EmailProcessor
from analytics import DemoAnalytics

def print_banner():
    """Print demo banner"""
    print("=" * 80)
    print("Gmail Service Demo - Email AI Platform")
    print("=" * 80)
    print()

def demo_gmail_service():
    """Demonstrate Gmail service functionality"""
    print("🔐 Initializing Gmail service...")
    
    # Initialize Gmail service
    gmail = GmailService()
    
    # Test authentication
    print("Testing authentication...")
    if not gmail.authenticate():
        print("❌ Authentication failed!")
        print("Please run: python scripts/gmail_oauth_setup.py")
        return False
    
    print("✅ Authentication successful!")
    
    # Test connection
    print("Testing API connection...")
    if not gmail.test_connection():
        print("❌ Connection failed!")
        return False
    
    print("✅ Connection successful!")
    
    # Test email fetching
    print("Fetching sample emails...")
    try:
        emails = gmail.fetch_emails(max_results=3)
        print(f"✅ Fetched {len(emails)} emails")
        
        # Display email details
        for i, email in enumerate(emails, 1):
            print(f"\n--- Email {i} ---")
            print(f"From: {email.sender}")
            print(f"Subject: {email.subject}")
            print(f"Date: {email.date}")
            print(f"Body preview: {email.body[:100]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Error fetching emails: {e}")
        return False

def demo_email_processing():
    """Demonstrate email processing"""
    print("\n" + "=" * 80)
    print("Email Processing Demo")
    print("=" * 80)
    
    # Initialize processor
    processor = EmailProcessor()
    
    if not processor.authenticate():
        print("❌ Processor authentication failed!")
        return False
    
    print("✅ Processor initialized!")
    
    # Process emails
    print("Processing emails...")
    try:
        processed_emails = processor.process_inbox(max_emails=3)
        print(f"✅ Processed {len(processed_emails)} emails")
        
        # Display results
        for email in processed_emails:
            print(f"\n--- Processed Email ---")
            print(f"Tracking: {email.tracking_number}")
            print(f"Category: {email.category}")
            print(f"Priority: {email.priority}")
            print(f"Confidence: {email.confidence:.2%}")
            print(f"Response Due: {email.response_due}")
            print(f"Actions: {', '.join(email.actions_taken)}")
        
        return processed_emails
        
    except Exception as e:
        print(f"❌ Error processing emails: {e}")
        return []

def demo_analytics(processed_emails):
    """Demonstrate analytics"""
    print("\n" + "=" * 80)
    print("Analytics Demo")
    print("=" * 80)
    
    # Initialize analytics
    analytics = DemoAnalytics()
    
    # Log processed emails
    for email in processed_emails:
        analytics.log_email_processing(email)
    
    print("✅ Analytics data logged!")
    
    # Get statistics
    stats = analytics.get_processing_stats(days=30)
    print(f"\nProcessing Statistics:")
    print(f"  Total emails: {stats.get('total_emails', 0)}")
    print(f"  Average confidence: {stats.get('avg_confidence', 0):.2%}")
    print(f"  Average processing time: {stats.get('avg_processing_time', 0):.0f}ms")
    
    # Calculate ROI
    roi = analytics.calculate_roi(len(processed_emails))
    print(f"\nROI Analysis:")
    print(f"  Emails processed: {roi['emails_processed']}")
    print(f"  Time saved: {roi['time_saved_hours']} hours")
    print(f"  Cost savings: ${roi['cost_savings']:.2f}")
    print(f"  AI costs: ${roi['ai_costs']:.2f}")
    print(f"  Net savings: ${roi['net_savings']:.2f}")
    print(f"  ROI: {roi['roi_percentage']:.0f}%")

def main():
    """Main demo function"""
    print_banner()
    
    # Demo Gmail service
    if not demo_gmail_service():
        print("\n❌ Gmail service demo failed!")
        return False
    
    # Demo email processing
    processed_emails = demo_email_processing()
    if not processed_emails:
        print("\n❌ Email processing demo failed!")
        return False
    
    # Demo analytics
    demo_analytics(processed_emails)
    
    print("\n" + "=" * 80)
    print("🎉 Gmail Service Demo Complete!")
    print("=" * 80)
    print("\nNext steps:")
    print("1. Set up OAuth credentials: python scripts/gmail_oauth_setup.py")
    print("2. Run full demo: python run_demo.py")
    print("3. Customize categories: edit src/config.py")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
