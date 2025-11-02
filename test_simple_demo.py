#!/usr/bin/env python3
"""
Simple Demo Test - No Unicode
Tests Gmail service and email processing without emoji characters
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def test_gmail_service():
    """Test Gmail service functionality"""
    print("Testing Gmail service...")
    
    try:
        from services.gmail_service import GmailService
        
        # Initialize Gmail service
        gmail = GmailService()
        
        # Test authentication
        if gmail.authenticate():
            print("[OK] Gmail authentication successful")
            
            # Test connection
            if gmail.test_connection():
                print("[OK] Gmail API connection successful")
                
                # Test email fetching
                emails = gmail.fetch_emails(max_results=3)
                print(f"[OK] Fetched {len(emails)} emails")
                
                return True
            else:
                print("[ERROR] Gmail API connection failed")
                return False
        else:
            print("[ERROR] Gmail authentication failed")
            return False
            
    except Exception as e:
        print(f"[ERROR] Gmail service error: {e}")
        return False

def test_email_processing():
    """Test email processing with AI classification"""
    print("Testing email processing...")
    
    try:
        from processor import EmailProcessor
        
        # Initialize processor
        processor = EmailProcessor()
        
        if processor.authenticate():
            print("[OK] Email processor initialized")
            
            # Process emails
            processed_emails = processor.process_inbox(max_emails=3)
            print(f"[OK] Processed {len(processed_emails)} emails")
            
            # Display results
            for i, email in enumerate(processed_emails, 1):
                print(f"Email {i}:")
                print(f"  Tracking: {email.tracking_number}")
                print(f"  Category: {email.category}")
                print(f"  Priority: {email.priority}")
                print(f"  Confidence: {email.confidence:.2%}")
                print(f"  From: {email.sender}")
                print(f"  Subject: {email.subject[:50]}...")
                print()
            
            return True
        else:
            print("[ERROR] Email processor authentication failed")
            return False
            
    except Exception as e:
        print(f"[ERROR] Email processing error: {e}")
        return False

def test_analytics():
    """Test analytics functionality"""
    print("Testing analytics...")
    
    try:
        from analytics import DemoAnalytics
        
        # Initialize analytics
        analytics = DemoAnalytics()
        
        # Test ROI calculation
        roi = analytics.calculate_roi(5)  # 5 emails
        print(f"[OK] ROI calculation successful")
        print(f"  Emails processed: {roi['emails_processed']}")
        print(f"  Time saved: {roi['time_saved_hours']} hours")
        print(f"  Cost savings: ${roi['cost_savings']:.2f}")
        print(f"  ROI: {roi['roi_percentage']:.0f}%")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Analytics error: {e}")
        return False

def main():
    """Main test function"""
    print("=" * 80)
    print("Simple Email AI Demo Test")
    print("=" * 80)
    print()
    
    # Test Gmail service
    gmail_ok = test_gmail_service()
    print()
    
    if not gmail_ok:
        print("Cannot proceed without Gmail service")
        return False
    
    # Test email processing
    processing_ok = test_email_processing()
    print()
    
    # Test analytics
    analytics_ok = test_analytics()
    print()
    
    # Summary
    print("=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"Gmail Service: {'OK' if gmail_ok else 'FAILED'}")
    print(f"Email Processing: {'OK' if processing_ok else 'FAILED'}")
    print(f"Analytics: {'OK' if analytics_ok else 'FAILED'}")
    print()
    
    if all([gmail_ok, processing_ok, analytics_ok]):
        print("[SUCCESS] All components working!")
        print("Your Email AI platform is ready to use.")
    else:
        print("[WARNING] Some components have issues.")
        print("Check the error messages above.")
    
    return all([gmail_ok, processing_ok, analytics_ok])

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
