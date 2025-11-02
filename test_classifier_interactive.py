#!/usr/bin/env python3
"""
Interactive AI Classifier Test
Test the AI classifier with your own email examples
"""

import sys
import os
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def create_test_email(subject, body, sender="test@example.com"):
    """Create a test email for classification"""
    from services.gmail_service import EmailData
    
    return EmailData(
        message_id="test",
        thread_id="test",
        sender=sender,
        subject=subject,
        body=body,
        date=datetime.now(),
        labels=[]
    )

def test_single_email():
    """Test classification of a single email"""
    print("=" * 60)
    print("Single Email Classification Test")
    print("=" * 60)
    print()
    
    try:
        from classifiers.ai_classifier import HybridClassifier
        
        # Initialize classifier
        classifier = HybridClassifier(project_id="devfest-demo-473414")
        print("AI Classifier initialized")
        print(f"Vertex AI Available: {classifier.is_vertex_ai_available()}")
        print()
        
        # Get email details from user
        print("Enter email details to classify:")
        print()
        
        subject = input("Subject: ").strip()
        if not subject:
            subject = "Test email"
        
        print("Body (press Enter twice when done):")
        body_lines = []
        while True:
            line = input()
            if line == "" and body_lines and body_lines[-1] == "":
                break
            body_lines.append(line)
        
        body = "\n".join(body_lines[:-1]) if body_lines else "Test email body"
        
        sender = input("Sender (optional): ").strip()
        if not sender:
            sender = "test@example.com"
        
        print()
        print("Classifying email...")
        print("-" * 40)
        
        # Create email and classify
        email = create_test_email(subject, body, sender)
        category, confidence, details = classifier.classify_email(email)
        
        # Display results
        print(f"Subject: {subject}")
        print(f"From: {sender}")
        print(f"Body: {body[:100]}{'...' if len(body) > 100 else ''}")
        print()
        print("Classification Results:")
        print(f"  Category: {category}")
        print(f"  Confidence: {confidence:.2%}")
        print(f"  Method: {details.get('method', 'unknown')}")
        print(f"  Processing Time: {details.get('processing_time_ms', 0):.0f}ms")
        
        # Show additional details
        if 'keyword_fallback' in details:
            fallback = details['keyword_fallback']
            print(f"  Keyword Fallback: {fallback['category']} ({fallback['confidence']:.2%})")
        elif 'ai_alternative' in details:
            alternative = details['ai_alternative']
            print(f"  AI Alternative: {alternative['category']} ({alternative['confidence']:.2%})")
        
        print()
        return True
        
    except Exception as e:
        print(f"[ERROR] Classification failed: {e}")
        return False

def test_predefined_examples():
    """Test with predefined email examples"""
    print("=" * 60)
    print("Predefined Examples Test")
    print("=" * 60)
    print()
    
    # Predefined test cases
    test_cases = [
        {
            "name": "Sales Inquiry",
            "subject": "Interested in your premium plan",
            "body": "Hi, I'm interested in upgrading to your premium plan. Can you send me pricing information and features?",
            "expected": "SALES_OPPORTUNITY"
        },
        {
            "name": "Technical Support",
            "subject": "App keeps crashing",
            "body": "The mobile app keeps crashing when I try to upload photos. This is very frustrating. Please help!",
            "expected": "SUPPORT_REQUEST"
        },
        {
            "name": "Billing Issue",
            "subject": "Incorrect charge on my account",
            "body": "I was charged $150 but I only signed up for the $50 plan. Please review my account and refund the difference.",
            "expected": "BILLING_PAYMENT"
        },
        {
            "name": "Partnership Proposal",
            "subject": "Strategic partnership opportunity",
            "body": "We're a leading tech company and would like to explore a strategic partnership with your organization. Let's schedule a call.",
            "expected": "PARTNERSHIP"
        },
        {
            "name": "Customer Complaint",
            "subject": "Terrible customer service",
            "body": "This is the worst experience I've ever had! Your support team is unresponsive and the product doesn't work as advertised. I want a refund!",
            "expected": "COMPLAINT"
        },
        {
            "name": "Meeting Request",
            "subject": "Demo meeting next week",
            "body": "Hi, I'd like to schedule a demo of your product for our team. Are you available Tuesday at 2 PM?",
            "expected": "APPOINTMENT"
        },
        {
            "name": "Feature Request",
            "subject": "Suggestion for improvement",
            "body": "Love your product! It would be even better if you could add dark mode. Many users have been requesting this feature.",
            "expected": "FEEDBACK"
        }
    ]
    
    try:
        from classifiers.ai_classifier import HybridClassifier
        
        # Initialize classifier
        classifier = HybridClassifier(project_id="devfest-demo-473414")
        
        print(f"Testing {len(test_cases)} predefined examples...")
        print()
        
        correct_predictions = 0
        total_predictions = len(test_cases)
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"Test {i}: {test_case['name']}")
            print(f"  Subject: {test_case['subject']}")
            print(f"  Expected: {test_case['expected']}")
            
            # Create email and classify
            email = create_test_email(test_case['subject'], test_case['body'])
            category, confidence, details = classifier.classify_email(email)
            
            # Check if prediction is correct
            is_correct = category == test_case['expected']
            if is_correct:
                correct_predictions += 1
            
            print(f"  Predicted: {category}")
            print(f"  Confidence: {confidence:.2%}")
            print(f"  Method: {details.get('method', 'unknown')}")
            print(f"  Correct: {'YES' if is_correct else 'NO'}")
            print()
        
        # Calculate accuracy
        accuracy = (correct_predictions / total_predictions) * 100
        print("=" * 60)
        print("Test Results Summary")
        print("=" * 60)
        print(f"Total Tests: {total_predictions}")
        print(f"Correct Predictions: {correct_predictions}")
        print(f"Accuracy: {accuracy:.1f}%")
        print()
        
        if accuracy >= 80:
            print("[SUCCESS] Excellent classification accuracy!")
        elif accuracy >= 60:
            print("[GOOD] Good classification accuracy")
        else:
            print("[NEEDS IMPROVEMENT] Consider tuning the classifier")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Predefined examples test failed: {e}")
        return False

def test_performance():
    """Test classifier performance with multiple emails"""
    print("=" * 60)
    print("Performance Test")
    print("=" * 60)
    print()
    
    try:
        from classifiers.ai_classifier import HybridClassifier
        import time
        
        # Initialize classifier
        classifier = HybridClassifier(project_id="devfest-demo-473414")
        
        # Create multiple test emails
        test_emails = []
        for i in range(10):
            email = create_test_email(
                f"Test email {i+1}",
                f"This is test email number {i+1} with some content for classification testing.",
                f"test{i+1}@example.com"
            )
            test_emails.append(email)
        
        print(f"Testing performance with {len(test_emails)} emails...")
        print()
        
        # Measure performance
        start_time = time.time()
        
        results = []
        for i, email in enumerate(test_emails, 1):
            category, confidence, details = classifier.classify_email(email)
            results.append({
                'email': i,
                'category': category,
                'confidence': confidence,
                'processing_time': details.get('processing_time_ms', 0)
            })
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # Calculate statistics
        avg_processing_time = sum(r['processing_time'] for r in results) / len(results)
        avg_confidence = sum(r['confidence'] for r in results) / len(results)
        
        print("Performance Results:")
        print(f"  Total Time: {total_time:.2f} seconds")
        print(f"  Emails per Second: {len(test_emails) / total_time:.1f}")
        print(f"  Average Processing Time: {avg_processing_time:.0f}ms per email")
        print(f"  Average Confidence: {avg_confidence:.2%}")
        print()
        
        # Show individual results
        print("Individual Results:")
        for result in results:
            print(f"  Email {result['email']}: {result['category']} ({result['confidence']:.2%}) - {result['processing_time']:.0f}ms")
        
        print()
        return True
        
    except Exception as e:
        print(f"[ERROR] Performance test failed: {e}")
        return False

def main():
    """Main test menu"""
    print("=" * 60)
    print("AI Classifier Interactive Test Suite")
    print("=" * 60)
    print()
    
    while True:
        print("Choose a test:")
        print("1. Test single email (interactive)")
        print("2. Test predefined examples")
        print("3. Performance test")
        print("4. Run all tests")
        print("5. Exit")
        print()
        
        choice = input("Enter your choice (1-5): ").strip()
        print()
        
        if choice == "1":
            test_single_email()
        elif choice == "2":
            test_predefined_examples()
        elif choice == "3":
            test_performance()
        elif choice == "4":
            print("Running all tests...")
            print()
            test_single_email()
            print()
            test_predefined_examples()
            print()
            test_performance()
        elif choice == "5":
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
