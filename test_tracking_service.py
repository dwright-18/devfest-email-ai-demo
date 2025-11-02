"""
Test Tracking Service - Comprehensive tests for tracking number generation
Tests the enhanced tracking service functionality
"""

import json
import os
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

# Add src to path
import sys
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from services.tracking_service import TrackingService
from services.gmail_service import EmailData


class TestTrackingService(unittest.TestCase):
    """Test cases for TrackingService"""
    
    def setUp(self):
        """Set up test environment"""
        # Create temporary directory for test data
        self.test_dir = tempfile.mkdtemp()
        self.tracking_service = TrackingService(data_dir=self.test_dir)
        
        # Create test email data
        self.test_email = EmailData(
            message_id="test123",
            thread_id="thread123",
            sender="test@example.com",
            subject="Test Subject",
            body="Test body content",
            date=datetime.now(),
            labels=[]
        )
    
    def tearDown(self):
        """Clean up test environment"""
        import shutil
        shutil.rmtree(self.test_dir, ignore_errors=True)
    
    def test_tracking_service_initialization(self):
        """Test tracking service initialization"""
        self.assertIsNotNone(self.tracking_service)
        self.assertEqual(self.tracking_service.data_dir, Path(self.test_dir))
        self.assertIn('counters', self.tracking_service.tracking_data)
        self.assertIn('generated_numbers', self.tracking_service.tracking_data)
        self.assertIn('metadata', self.tracking_service.tracking_data)
    
    def test_generate_basic_tracking_number(self):
        """Test basic tracking number generation"""
        category = "CUSTOMER_INQUIRY"
        tracking_number = self.tracking_service.generate_tracking_number(category)
        
        # Should start with INQ prefix
        self.assertTrue(tracking_number.startswith("INQ-"))
        self.assertEqual(len(tracking_number), 8)  # INQ-0001 format
        
        # Should be unique
        tracking_number2 = self.tracking_service.generate_tracking_number(category)
        self.assertNotEqual(tracking_number, tracking_number2)
    
    def test_generate_enhanced_tracking_number(self):
        """Test enhanced tracking number generation"""
        category = "SALES_OPPORTUNITY"
        tracking_number = self.tracking_service.generate_enhanced_tracking_number(
            category, self.test_email
        )
        
        # Should contain timestamp and sender hash
        parts = tracking_number.split('-')
        self.assertEqual(len(parts), 4)  # SALE-NUMBER-TIMESTAMP-HASH
        self.assertTrue(parts[0] == "SALE")
        self.assertTrue(parts[1].isdigit())
        self.assertTrue(len(parts[2]) == 6)  # YYMMDD format
        self.assertTrue(len(parts[3]) == 4)  # Hash length
    
    def test_tracking_number_uniqueness(self):
        """Test that tracking numbers are unique"""
        category = "SUPPORT_REQUEST"
        generated_numbers = set()
        
        # Generate 100 tracking numbers
        for _ in range(100):
            tracking_number = self.tracking_service.generate_tracking_number(category)
            self.assertNotIn(tracking_number, generated_numbers)
            generated_numbers.add(tracking_number)
        
        self.assertEqual(len(generated_numbers), 100)
    
    def test_validate_tracking_number(self):
        """Test tracking number validation"""
        # Valid tracking number
        tracking_number = self.tracking_service.generate_tracking_number("CUSTOMER_INQUIRY")
        is_valid, message = self.tracking_service.validate_tracking_number(tracking_number)
        self.assertTrue(is_valid)
        self.assertEqual(message, "Valid and unique")
        
        # Invalid format
        is_valid, message = self.tracking_service.validate_tracking_number("INVALID")
        self.assertFalse(is_valid)
        self.assertIn("Invalid format", message)
        
        # Empty tracking number
        is_valid, message = self.tracking_service.validate_tracking_number("")
        self.assertFalse(is_valid)
        self.assertEqual(message, "Tracking number cannot be empty")
    
    def test_tracking_stats(self):
        """Test tracking statistics"""
        # Generate some tracking numbers
        categories = ["CUSTOMER_INQUIRY", "SALES_OPPORTUNITY", "SUPPORT_REQUEST"]
        for category in categories:
            for _ in range(5):
                self.tracking_service.generate_tracking_number(category)
        
        stats = self.tracking_service.get_tracking_stats()
        
        self.assertIn('total_generated', stats)
        self.assertIn('by_category', stats)
        self.assertIn('recent_activity', stats)
        self.assertIn('data_file_size', stats)
        
        self.assertEqual(stats['total_generated'], 15)
        self.assertEqual(stats['by_category']['CUSTOMER_INQUIRY'], 5)
        self.assertEqual(stats['by_category']['SALES_OPPORTUNITY'], 5)
        self.assertEqual(stats['by_category']['SUPPORT_REQUEST'], 5)
    
    def test_search_tracking_numbers(self):
        """Test tracking number search functionality"""
        # Generate tracking numbers
        categories = ["CUSTOMER_INQUIRY", "SALES_OPPORTUNITY"]
        for category in categories:
            for _ in range(3):
                self.tracking_service.generate_tracking_number(category)
        
        # Search all
        all_numbers = self.tracking_service.search_tracking_numbers()
        self.assertEqual(len(all_numbers), 6)
        
        # Search by category
        inquiry_numbers = self.tracking_service.search_tracking_numbers(category="CUSTOMER_INQUIRY")
        self.assertEqual(len(inquiry_numbers), 3)
        self.assertTrue(all(num.startswith("INQ-") for num in inquiry_numbers))
        
        # Search by query
        sale_numbers = self.tracking_service.search_tracking_numbers(query="SALE")
        self.assertEqual(len(sale_numbers), 3)
        self.assertTrue(all(num.startswith("SALE-") for num in sale_numbers))
    
    def test_data_persistence(self):
        """Test that tracking data persists across service instances"""
        # Generate some tracking numbers
        category = "CUSTOMER_INQUIRY"
        tracking_numbers = []
        for _ in range(5):
            tracking_number = self.tracking_service.generate_tracking_number(category)
            tracking_numbers.append(tracking_number)
        
        # Create new service instance (simulates restart)
        new_service = TrackingService(data_dir=self.test_dir)
        
        # Check that data was persisted
        self.assertEqual(new_service.tracking_data['counters'][category], 5)
        self.assertEqual(len(new_service.tracking_data['generated_numbers']), 5)
        
        # Verify all previously generated numbers are still tracked
        for tracking_number in tracking_numbers:
            self.assertIn(tracking_number, new_service.tracking_data['generated_numbers'])
    
    def test_export_import_tracking_data(self):
        """Test tracking data export and import"""
        # Generate some data
        for category in ["CUSTOMER_INQUIRY", "SALES_OPPORTUNITY"]:
            for _ in range(3):
                self.tracking_service.generate_tracking_number(category)
        
        # Export data
        export_file = self.tracking_service.export_tracking_data()
        self.assertTrue(os.path.exists(export_file))
        
        # Create new service and import data
        new_test_dir = tempfile.mkdtemp()
        new_service = TrackingService(data_dir=new_test_dir)
        
        # Import should succeed
        success = new_service.import_tracking_data(export_file)
        self.assertTrue(success)
        
        # Verify imported data
        stats = new_service.get_tracking_stats()
        self.assertEqual(stats['total_generated'], 6)
        
        # Clean up
        import shutil
        shutil.rmtree(new_test_dir, ignore_errors=True)
    
    def test_cleanup_old_data(self):
        """Test cleanup of old tracking data"""
        # Generate some tracking numbers
        for _ in range(10):
            self.tracking_service.generate_tracking_number("CUSTOMER_INQUIRY")
        
        # Cleanup should not affect current data
        cleaned_count = self.tracking_service.cleanup_old_data()
        
        # Should still have all tracking numbers
        stats = self.tracking_service.get_tracking_stats()
        self.assertEqual(stats['total_generated'], 10)
    
    def test_custom_prefix(self):
        """Test tracking number generation with custom prefix"""
        category = "CUSTOMER_INQUIRY"
        custom_prefix = "CUSTOM"
        
        tracking_number = self.tracking_service.generate_tracking_number(category, custom_prefix)
        self.assertTrue(tracking_number.startswith("CUSTOM-"))
    
    def test_error_handling(self):
        """Test error handling in tracking service"""
        # Test with invalid category
        tracking_number = self.tracking_service.generate_tracking_number("INVALID_CATEGORY")
        self.assertTrue(tracking_number.startswith("GEN-"))  # Should use default prefix
        
        # Test with None values
        tracking_number = self.tracking_service.generate_tracking_number(None)
        self.assertTrue(tracking_number.startswith("GEN-"))


class TestTrackingIntegration(unittest.TestCase):
    """Integration tests for tracking service with email processor"""
    
    def setUp(self):
        """Set up integration test environment"""
        self.test_dir = tempfile.mkdtemp()
        self.tracking_service = TrackingService(data_dir=self.test_dir)
    
    def tearDown(self):
        """Clean up integration test environment"""
        import shutil
        shutil.rmtree(self.test_dir, ignore_errors=True)
    
    def test_tracking_with_email_categories(self):
        """Test tracking number generation for different email categories"""
        from config import EMAIL_CATEGORIES
        
        for category, config in EMAIL_CATEGORIES.items():
            tracking_number = self.tracking_service.generate_tracking_number(category)
            expected_prefix = config['tracking_prefix']
            self.assertTrue(tracking_number.startswith(f"{expected_prefix}-"))
    
    def test_tracking_analytics_integration(self):
        """Test tracking analytics integration"""
        # Generate tracking numbers for different categories
        categories = ["CUSTOMER_INQUIRY", "SALES_OPPORTUNITY", "SUPPORT_REQUEST"]
        for category in categories:
            for _ in range(5):
                self.tracking_service.generate_tracking_number(category)
        
        # Get analytics
        stats = self.tracking_service.get_tracking_stats()
        
        # Verify analytics data
        self.assertEqual(stats['total_generated'], 15)
        self.assertEqual(len(stats['by_category']), 3)
        
        for category in categories:
            self.assertEqual(stats['by_category'][category], 5)


def run_tracking_tests():
    """Run all tracking service tests"""
    print("Running Tracking Service Tests...")
    print("=" * 50)
    
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test cases
    test_suite.addTest(unittest.makeSuite(TestTrackingService))
    test_suite.addTest(unittest.makeSuite(TestTrackingIntegration))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Print summary
    print("\n" + "=" * 50)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.failures:
        print("\nFailures:")
        for test, traceback in result.failures:
            print(f"- {test}: {traceback}")
    
    if result.errors:
        print("\nErrors:")
        for test, traceback in result.errors:
            print(f"- {test}: {traceback}")
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tracking_tests()
    exit(0 if success else 1)
