#!/usr/bin/env python3
"""
AI Classifier Test
Tests the hybrid keyword + Vertex AI classification system
"""

import sys
import os
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def create_test_emails():
    """Create test email data for classification"""
    from services.gmail_service import EmailData
    
    test_emails = [
        EmailData(
            message_id="test1",
            thread_id="test1",
            sender="customer@example.com",
            subject="Question about your product pricing",
            body="Hi, I'm interested in your product but I have some questions about the pricing. Can you help me understand the different plans available?",
            date=datetime.now(),
            labels=[]
        ),
        EmailData(
            message_id="test2",
            thread_id="test2",
            sender="buyer@company.com",
            subject="Purchase inquiry - urgent",
            body="We need to buy 100 units of your product immediately. Please send us a quote and availability. This is urgent for our project deadline.",
            date=datetime.now(),
            labels=[]
        ),
        EmailData(
            message_id="test3",
            thread_id="test3",
            sender="user@example.com",
            subject="Bug report - application not working",
            body="The application is crashing when I try to upload files. I get an error message every time. This is blocking my work. Please fix this ASAP.",
            date=datetime.now(),
            labels=[]
        ),
        EmailData(
            message_id="test4",
            thread_id="test4",
            sender="billing@client.com",
            subject="Invoice payment issue",
            body="We received an invoice for $500 but we already paid this amount last month. Can you check your records and confirm? We need this resolved quickly.",
            date=datetime.now(),
            labels=[]
        ),
        EmailData(
            message_id="test5",
            thread_id="test5",
            sender="partner@business.com",
            subject="Partnership opportunity",
            body="We're interested in forming a strategic partnership with your company. We believe there's great synergy between our products and services. Let's schedule a meeting to discuss.",
            date=datetime.now(),
            labels=[]
        ),
        EmailData(
            message_id="test6",
            thread_id="test6",
            sender="angry@customer.com",
            subject="Terrible service - I want a refund",
            body="This is the worst service I've ever experienced! The product doesn't work as advertised and your support team is unresponsive. I want a full refund immediately!",
            date=datetime.now(),
            labels=[]
        ),
        EmailData(
            message_id="test7",
            thread_id="test7",
            sender="scheduler@meeting.com",
            subject="Meeting request for next week",
            body="Hi, I'd like to schedule a demo meeting for next week. Are you available Tuesday or Wednesday afternoon? Please let me know what works best for you.",
            date=datetime.now(),
            labels=[]
        ),
        EmailData(
            message_id="test8",
            thread_id="test8",
            sender="feedback@user.com",
            subject="Feature suggestion",
            body="I love your product! It would be even better if you could add a dark mode theme. Many users have been requesting this feature. Keep up the great work!",
            date=datetime.now(),
            labels=[]
        )
    ]
    
    return test_emails

def test_keyword_classifier():
    """Test keyword-based classification"""
    print("Testing Keyword Classifier...")
    print("-" * 50)
    
    try:
        from classifiers.keyword_classifier import KeywordClassifier
        
        classifier = KeywordClassifier()
        test_emails = create_test_emails()
        
        print(f"Testing {len(test_emails)} emails...")
        print()
        
        for i, email in enumerate(test_emails, 1):
            category, confidence, details = classifier.classify_email(email)
            
            print(f"Email {i}: {email.subject}")
            print(f"  Category: {category}")
            print(f"  Confidence: {confidence:.2%}")
            print(f"  Method: {details.get('method', 'unknown')}")
            print(f"  Matched keywords: {details.get('details', {}).get('matched_keywords', [])}")
            print()
        
        # Get classifier stats
        stats = classifier.get_classification_stats()
        print(f"Classifier Stats:")
        print(f"  Categories: {stats['total_categories']}")
        print(f"  Keywords: {stats['total_keywords']}")
        print(f"  Threshold: {stats['confidence_threshold']}")
        print()
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Keyword classifier test failed: {e}")
        return False

def test_hybrid_classifier():
    """Test hybrid AI classifier"""
    print("Testing Hybrid AI Classifier...")
    print("-" * 50)
    
    try:
        from classifiers.ai_classifier import HybridClassifier
        
        # Initialize with project ID (optional)
        classifier = HybridClassifier(project_id="devfest-demo-473414")
        test_emails = create_test_emails()
        
        print(f"Testing {len(test_emails)} emails...")
        print(f"Vertex AI Available: {classifier.is_vertex_ai_available()}")
        print()
        
        for i, email in enumerate(test_emails, 1):
            category, confidence, details = classifier.classify_email(email)
            
            print(f"Email {i}: {email.subject}")
            print(f"  Category: {category}")
            print(f"  Confidence: {confidence:.2%}")
            print(f"  Method: {details.get('method', 'unknown')}")
            print(f"  Processing Time: {details.get('processing_time_ms', 0):.0f}ms")
            
            # Show additional details if available
            if 'keyword_fallback' in details:
                fallback = details['keyword_fallback']
                print(f"  Keyword Fallback: {fallback['category']} ({fallback['confidence']:.2%})")
            elif 'ai_alternative' in details:
                alternative = details['ai_alternative']
                print(f"  AI Alternative: {alternative['category']} ({alternative['confidence']:.2%})")
            
            print()
        
        # Get classifier stats
        stats = classifier.get_classification_stats()
        print(f"Hybrid Classifier Stats:")
        print(f"  Total Classifications: {stats['total_classifications']}")
        print(f"  Keyword Classifications: {stats['keyword_classifications']}")
        print(f"  AI Classifications: {stats['ai_classifications']}")
        print(f"  Average Confidence: {stats['avg_confidence']:.2%}")
        print()
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Hybrid classifier test failed: {e}")
        return False

def test_email_processing():
    """Test email processing with AI classifier"""
    print("Testing Email Processing with AI Classifier...")
    print("-" * 50)
    
    try:
        from processor import EmailProcessor
        
        # Initialize processor with AI classifier
        processor = EmailProcessor(project_id="devfest-demo-473414")
        
        print("Processor initialized with AI classifier")
        
        # Test with mock emails (since we don't have real Gmail access in this test)
        test_emails = create_test_emails()
        
        print(f"Processing {len(test_emails)} test emails...")
        print()
        
        processed_count = 0
        for email in test_emails:
            try:
                processed = processor._process_single_email(email)
                if processed:
                    processed_count += 1
                    print(f"Processed: {processed.tracking_number} - {processed.category} ({processed.confidence:.2%})")
            except Exception as e:
                print(f"Error processing email: {e}")
        
        print(f"\nSuccessfully processed {processed_count} emails")
        
        # Get processor stats
        stats = processor.get_stats()
        print(f"\nProcessor Stats:")
        print(f"  Total Processed: {stats['total_processed']}")
        print(f"  Categories: {stats['categories']}")
        print(f"  Average Processing Time: {stats['avg_processing_time']:.0f}ms")
        
        if 'ai_classifier' in stats:
            ai_stats = stats['ai_classifier']
            print(f"  AI Classifier:")
            print(f"    Keyword Classifications: {ai_stats['keyword_classifications']}")
            print(f"    AI Classifications: {ai_stats['ai_classifications']}")
            print(f"    Average Confidence: {ai_stats['avg_confidence']:.2%}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Email processing test failed: {e}")
        return False

def main():
    """Main test function"""
    print("=" * 80)
    print("AI Classifier Test Suite")
    print("=" * 80)
    print()
    
    # Test keyword classifier
    keyword_ok = test_keyword_classifier()
    print()
    
    # Test hybrid classifier
    hybrid_ok = test_hybrid_classifier()
    print()
    
    # Test email processing
    processing_ok = test_email_processing()
    print()
    
    # Summary
    print("=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"Keyword Classifier: {'OK' if keyword_ok else 'FAILED'}")
    print(f"Hybrid Classifier: {'OK' if hybrid_ok else 'FAILED'}")
    print(f"Email Processing: {'OK' if processing_ok else 'FAILED'}")
    print()
    
    if all([keyword_ok, hybrid_ok, processing_ok]):
        print("[SUCCESS] AI Classifier implementation complete!")
        print("Your hybrid keyword + Vertex AI classification system is ready.")
    else:
        print("[WARNING] Some tests failed. Check the error messages above.")
    
    return all([keyword_ok, hybrid_ok, processing_ok])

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
