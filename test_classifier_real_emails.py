#!/usr/bin/env python3
"""
Real Email Classification Test
Test the AI classifier with actual Gmail emails
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def test_with_real_emails():
    """Test classifier with real Gmail emails"""
    print("=" * 60)
    print("Real Email Classification Test")
    print("=" * 60)
    print()
    
    try:
        from processor import EmailProcessor
        
        # Initialize processor with AI classifier
        processor = EmailProcessor(project_id="devfest-demo-473414")
        
        print("Initializing email processor with AI classifier...")
        
        # Authenticate with Gmail
        if not processor.authenticate():
            print("[ERROR] Gmail authentication failed")
            return False
        
        print("[OK] Gmail authentication successful")
        print()
        
        # Get number of emails to test
        try:
            num_emails = int(input("How many emails to test (1-10): ") or "3")
            num_emails = max(1, min(10, num_emails))
        except ValueError:
            num_emails = 3
        
        print(f"Fetching and classifying {num_emails} emails...")
        print()
        
        # Process emails
        processed_emails = processor.process_inbox(max_emails=num_emails)
        
        if not processed_emails:
            print("No emails found in inbox")
            return True
        
        print(f"Successfully processed {len(processed_emails)} emails")
        print()
        
        # Display results
        print("Classification Results:")
        print("-" * 60)
        
        for i, email in enumerate(processed_emails, 1):
            print(f"Email {i}:")
            print(f"  From: {email.sender}")
            print(f"  Subject: {email.subject}")
            print(f"  Category: {email.category}")
            print(f"  Priority: {email.priority}")
            print(f"  Confidence: {email.confidence:.2%}")
            print(f"  Tracking: {email.tracking_number}")
            print(f"  Response Due: {email.response_due.strftime('%Y-%m-%d %H:%M')}")
            print(f"  Processing Time: {email.processing_time_ms}ms")
            print(f"  Actions: {', '.join(email.actions_taken[:3])}")
            print()
        
        # Get statistics
        stats = processor.get_stats()
        print("Processing Statistics:")
        print(f"  Total Processed: {stats['total_processed']}")
        print(f"  Categories: {stats['categories']}")
        print(f"  Average Processing Time: {stats['avg_processing_time']:.0f}ms")
        
        if 'ai_classifier' in stats:
            ai_stats = stats['ai_classifier']
            print(f"  AI Classifier:")
            print(f"    Keyword Classifications: {ai_stats['keyword_classifications']}")
            print(f"    AI Classifications: {ai_stats['ai_classifications']}")
            print(f"    Average Confidence: {ai_stats['avg_confidence']:.2%}")
        
        print()
        return True
        
    except Exception as e:
        print(f"[ERROR] Real email test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_specific_email_query():
    """Test classifier with specific Gmail query"""
    print("=" * 60)
    print("Specific Email Query Test")
    print("=" * 60)
    print()
    
    try:
        from services.gmail_service import GmailService
        from classifiers.ai_classifier import HybridClassifier
        
        # Initialize services
        gmail = GmailService()
        classifier = HybridClassifier(project_id="devfest-demo-473414")
        
        # Authenticate
        if not gmail.authenticate():
            print("[ERROR] Gmail authentication failed")
            return False
        
        print("[OK] Gmail authentication successful")
        print()
        
        # Get query from user
        print("Enter Gmail search query (e.g., 'is:unread', 'from:specific@email.com'):")
        query = input("Query: ").strip()
        if not query:
            query = "is:unread"
        
        print(f"Searching for emails with query: '{query}'")
        print()
        
        # Fetch emails
        emails = gmail.fetch_emails(max_results=5, query=query)
        
        if not emails:
            print("No emails found matching the query")
            return True
        
        print(f"Found {len(emails)} emails")
        print()
        
        # Classify each email
        for i, email in enumerate(emails, 1):
            print(f"Email {i}:")
            print(f"  From: {email.sender}")
            print(f"  Subject: {email.subject}")
            print(f"  Date: {email.date}")
            print(f"  Body preview: {email.body[:100]}...")
            
            # Classify
            category, confidence, details = classifier.classify_email(email)
            
            print(f"  Classification:")
            print(f"    Category: {category}")
            print(f"    Confidence: {confidence:.2%}")
            print(f"    Method: {details.get('method', 'unknown')}")
            print(f"    Processing Time: {details.get('processing_time_ms', 0):.0f}ms")
            print()
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Specific email query test failed: {e}")
        return False

def main():
    """Main test menu"""
    print("=" * 60)
    print("Real Email Classification Test Suite")
    print("=" * 60)
    print()
    
    while True:
        print("Choose a test:")
        print("1. Test with real Gmail emails (process inbox)")
        print("2. Test with specific Gmail query")
        print("3. Exit")
        print()
        
        choice = input("Enter your choice (1-3): ").strip()
        print()
        
        if choice == "1":
            test_with_real_emails()
        elif choice == "2":
            test_specific_email_query()
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")
        
        print()
        input("Press Enter to continue...")
        print()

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
