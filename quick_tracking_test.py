"""
Quick Tracking Test - Simple test script for tracking system
Run this to quickly verify the tracking system is working
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from services.tracking_service import TrackingService
from services.gmail_service import EmailData
from datetime import datetime


def quick_test():
    """Run a quick test of the tracking system"""
    print("🧪 Quick Tracking System Test")
    print("=" * 40)
    
    try:
        # Initialize tracking service
        print("1. Initializing tracking service...")
        tracking_service = TrackingService(data_dir="test_data")
        print("   ✅ Service initialized successfully")
        
        # Test basic tracking number generation
        print("\n2. Testing basic tracking number generation...")
        categories = ["CUSTOMER_INQUIRY", "SALES_OPPORTUNITY", "SUPPORT_REQUEST"]
        
        for category in categories:
            tracking_number = tracking_service.generate_tracking_number(category)
            print(f"   {category}: {tracking_number}")
        
        print("   ✅ Basic tracking numbers generated")
        
        # Test enhanced tracking
        print("\n3. Testing enhanced tracking number generation...")
        test_email = EmailData(
            message_id="test123",
            thread_id="thread123", 
            sender="test@example.com",
            subject="Test Email",
            body="Test content",
            date=datetime.now(),
            labels=[]
        )
        
        enhanced_number = tracking_service.generate_enhanced_tracking_number(
            "CUSTOMER_INQUIRY", test_email
        )
        print(f"   Enhanced tracking number: {enhanced_number}")
        print("   ✅ Enhanced tracking number generated")
        
        # Test validation
        print("\n4. Testing tracking number validation...")
        test_cases = [
            ("INQ-0001", "Valid format"),
            ("INVALID", "Invalid format"),
            ("", "Empty string")
        ]
        
        for tracking_number, description in test_cases:
            is_valid, message = tracking_service.validate_tracking_number(tracking_number)
            status = "✅" if is_valid else "❌"
            print(f"   {status} {description}: {message}")
        
        # Test statistics
        print("\n5. Testing tracking statistics...")
        stats = tracking_service.get_tracking_stats()
        print(f"   Total generated: {stats['total_generated']}")
        print(f"   Categories: {list(stats['by_category'].keys())}")
        print("   ✅ Statistics retrieved successfully")
        
        # Test search
        print("\n6. Testing search functionality...")
        all_numbers = tracking_service.search_tracking_numbers()
        inquiry_numbers = tracking_service.search_tracking_numbers(category="CUSTOMER_INQUIRY")
        
        print(f"   Total tracking numbers: {len(all_numbers)}")
        print(f"   Customer inquiries: {len(inquiry_numbers)}")
        print("   ✅ Search functionality working")
        
        print("\n🎉 All tests passed! Tracking system is working correctly.")
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        # Clean up test data
        import shutil
        if Path("test_data").exists():
            shutil.rmtree("test_data", ignore_errors=True)
            print("\n🧹 Cleaned up test data")


def test_integration():
    """Test integration with email processor"""
    print("\n🔗 Testing Email Processor Integration")
    print("=" * 40)
    
    try:
        from processor import EmailProcessor
        
        # Initialize processor
        processor = EmailProcessor()
        
        # Test tracking methods
        print("1. Testing processor tracking methods...")
        
        # Test validation
        is_valid, message = processor.validate_tracking_number("INQ-0001")
        print(f"   Validation test: {is_valid} - {message}")
        
        # Test statistics
        stats = processor.get_tracking_stats()
        print(f"   Statistics: {stats['total_generated']} total generated")
        
        # Test search
        results = processor.search_tracking_numbers(category="CUSTOMER_INQUIRY")
        print(f"   Search results: {len(results)} customer inquiries found")
        
        print("   ✅ Email processor integration working")
        return True
        
    except Exception as e:
        print(f"   ❌ Integration test failed: {e}")
        return False


def main():
    """Run all quick tests"""
    print("🚀 Quick Tracking System Test Suite")
    print("=" * 50)
    
    # Run basic tests
    basic_success = quick_test()
    
    # Run integration tests
    integration_success = test_integration()
    
    # Summary
    print("\n📊 Test Summary")
    print("=" * 20)
    print(f"Basic Tests: {'✅ PASSED' if basic_success else '❌ FAILED'}")
    print(f"Integration Tests: {'✅ PASSED' if integration_success else '❌ FAILED'}")
    
    if basic_success and integration_success:
        print("\n🎉 All tests passed! Your tracking system is ready to use.")
        return True
    else:
        print("\n⚠️  Some tests failed. Check the output above for details.")
        return False


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
