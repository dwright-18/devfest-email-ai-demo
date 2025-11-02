"""
Demo Tracking System - Demonstration of enhanced tracking number generation
Shows the capabilities of the new tracking service
"""

import sys
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from services.tracking_service import TrackingService
from services.gmail_service import EmailData
from config import EMAIL_CATEGORIES


def demo_basic_tracking():
    """Demonstrate basic tracking number generation"""
    print("🔢 Basic Tracking Number Generation")
    print("=" * 50)
    
    tracking_service = TrackingService(data_dir="demo_data")
    
    # Generate tracking numbers for different categories
    categories = ["CUSTOMER_INQUIRY", "SALES_OPPORTUNITY", "SUPPORT_REQUEST", "COMPLAINT"]
    
    print("Generating tracking numbers for different categories:")
    for category in categories:
        prefix = EMAIL_CATEGORIES[category]['tracking_prefix']
        tracking_number = tracking_service.generate_tracking_number(category)
        print(f"  {category}: {tracking_number} (prefix: {prefix})")
    
    print()


def demo_enhanced_tracking():
    """Demonstrate enhanced tracking number generation"""
    print("🚀 Enhanced Tracking Number Generation")
    print("=" * 50)
    
    tracking_service = TrackingService(data_dir="demo_data")
    
    # Create test email data
    test_email = EmailData(
        message_id="demo123",
        thread_id="thread123",
        sender="customer@example.com",
        subject="Demo Email Subject",
        body="This is a demo email for tracking purposes",
        date=datetime.now(),
        labels=[]
    )
    
    # Generate enhanced tracking numbers
    categories = ["CUSTOMER_INQUIRY", "SALES_OPPORTUNITY"]
    
    print("Enhanced tracking numbers with timestamp and sender hash:")
    for category in categories:
        tracking_number = tracking_service.generate_enhanced_tracking_number(
            category, test_email
        )
        print(f"  {category}: {tracking_number}")
    
    print()


def demo_tracking_validation():
    """Demonstrate tracking number validation"""
    print("✅ Tracking Number Validation")
    print("=" * 50)
    
    tracking_service = TrackingService(data_dir="demo_data")
    
    # Generate a valid tracking number
    valid_number = tracking_service.generate_tracking_number("CUSTOMER_INQUIRY")
    
    # Test validation
    test_cases = [
        (valid_number, "Valid generated number"),
        ("INQ-0001", "Valid format"),
        ("INVALID", "Invalid format"),
        ("", "Empty string"),
        ("INQ-abc", "Invalid number part"),
        ("SALE-0001", "Valid but different category")
    ]
    
    for tracking_number, description in test_cases:
        is_valid, message = tracking_service.validate_tracking_number(tracking_number)
        status = "✅" if is_valid else "❌"
        print(f"  {status} {description}: '{tracking_number}' - {message}")
    
    print()


def demo_tracking_analytics():
    """Demonstrate tracking analytics"""
    print("📊 Tracking Analytics")
    print("=" * 50)
    
    tracking_service = TrackingService(data_dir="demo_data")
    
    # Generate some tracking numbers for analytics
    categories = ["CUSTOMER_INQUIRY", "SALES_OPPORTUNITY", "SUPPORT_REQUEST"]
    for category in categories:
        for i in range(3):
            tracking_service.generate_tracking_number(category)
    
    # Get analytics
    stats = tracking_service.get_tracking_stats()
    
    print("Tracking Statistics:")
    print(f"  Total Generated: {stats['total_generated']}")
    print(f"  Data File Size: {stats['data_file_size']} bytes")
    print(f"  By Category:")
    
    for category, count in stats['by_category'].items():
        print(f"    {category}: {count}")
    
    print()


def demo_tracking_search():
    """Demonstrate tracking number search"""
    print("🔍 Tracking Number Search")
    print("=" * 50)
    
    tracking_service = TrackingService(data_dir="demo_data")
    
    # Generate some tracking numbers
    categories = ["CUSTOMER_INQUIRY", "SALES_OPPORTUNITY", "SUPPORT_REQUEST"]
    for category in categories:
        for i in range(2):
            tracking_service.generate_tracking_number(category)
    
    # Search demonstrations
    print("Search Results:")
    
    # Search all
    all_numbers = tracking_service.search_tracking_numbers()
    print(f"  All tracking numbers ({len(all_numbers)}): {all_numbers[:3]}...")
    
    # Search by category
    inquiry_numbers = tracking_service.search_tracking_numbers(category="CUSTOMER_INQUIRY")
    print(f"  Customer Inquiries: {inquiry_numbers}")
    
    # Search by query
    sale_numbers = tracking_service.search_tracking_numbers(query="SALE")
    print(f"  Sales related: {sale_numbers}")
    
    print()


def demo_tracking_persistence():
    """Demonstrate tracking data persistence"""
    print("💾 Tracking Data Persistence")
    print("=" * 50)
    
    # Create first service instance
    tracking_service1 = TrackingService(data_dir="demo_data")
    
    # Generate some tracking numbers
    print("Generating tracking numbers with first service:")
    for i in range(3):
        tracking_number = tracking_service1.generate_tracking_number("CUSTOMER_INQUIRY")
        print(f"  Generated: {tracking_number}")
    
    # Create second service instance (simulates application restart)
    tracking_service2 = TrackingService(data_dir="demo_data")
    
    # Check that data was persisted
    stats = tracking_service2.get_tracking_stats()
    print(f"\nSecond service found {stats['total_generated']} existing tracking numbers")
    print(f"Customer Inquiry counter: {stats['by_category'].get('CUSTOMER_INQUIRY', 0)}")
    
    # Generate new tracking number (should continue from where we left off)
    new_number = tracking_service2.generate_tracking_number("CUSTOMER_INQUIRY")
    print(f"New tracking number: {new_number}")
    
    print()


def demo_tracking_export_import():
    """Demonstrate tracking data export and import"""
    print("📤📥 Tracking Data Export/Import")
    print("=" * 50)
    
    # Create source service
    source_service = TrackingService(data_dir="demo_data")
    
    # Generate some data
    print("Generating tracking numbers in source service:")
    for category in ["CUSTOMER_INQUIRY", "SALES_OPPORTUNITY"]:
        for i in range(2):
            tracking_number = source_service.generate_tracking_number(category)
            print(f"  {category}: {tracking_number}")
    
    # Export data
    export_file = source_service.export_tracking_data()
    print(f"\nExported data to: {export_file}")
    
    # Create new service and import
    import_service = TrackingService(data_dir="demo_import_data")
    success = import_service.import_tracking_data(export_file)
    
    if success:
        print("✅ Import successful!")
        stats = import_service.get_tracking_stats()
        print(f"Imported {stats['total_generated']} tracking numbers")
    else:
        print("❌ Import failed!")
    
    print()


def main():
    """Run all tracking system demonstrations"""
    print("🎯 Enhanced Tracking Number Generation System Demo")
    print("=" * 60)
    print()
    
    try:
        # Run all demonstrations
        demo_basic_tracking()
        demo_enhanced_tracking()
        demo_tracking_validation()
        demo_tracking_analytics()
        demo_tracking_search()
        demo_tracking_persistence()
        demo_tracking_export_import()
        
        print("🎉 Demo completed successfully!")
        print("\nKey Features Demonstrated:")
        print("  ✅ Unique tracking number generation")
        print("  ✅ Category-specific prefixes")
        print("  ✅ Enhanced tracking with timestamps and hashes")
        print("  ✅ Validation and format checking")
        print("  ✅ Analytics and statistics")
        print("  ✅ Search functionality")
        print("  ✅ Data persistence across restarts")
        print("  ✅ Export/import capabilities")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Clean up demo data
        import shutil
        for demo_dir in ["demo_data", "demo_import_data"]:
            if Path(demo_dir).exists():
                shutil.rmtree(demo_dir, ignore_errors=True)
                print(f"Cleaned up {demo_dir}")


if __name__ == "__main__":
    main()
