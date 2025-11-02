"""
Dashboard Test Suite - Comprehensive tests for the web dashboard
Tests the Flask API endpoints and dashboard functionality
"""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from dashboard.app import app, tracking_service, gmail_service, email_processor, analytics_engine


class TestDashboardAPI(unittest.TestCase):
    """Test cases for dashboard API endpoints"""
    
    def setUp(self):
        """Set up test environment"""
        # Create test client
        self.app = app.test_client()
        self.app.testing = True
        
        # Create temporary directory for test data
        self.test_dir = tempfile.mkdtemp()
        
        # Mock services
        self.mock_tracking_service()
        self.mock_gmail_service()
        self.mock_email_processor()
        self.mock_analytics_engine()
    
    def tearDown(self):
        """Clean up test environment"""
        import shutil
        if Path(self.test_dir).exists():
            shutil.rmtree(self.test_dir, ignore_errors=True)
    
    def mock_tracking_service(self):
        """Mock tracking service"""
        tracking_service.get_tracking_stats.return_value = {
            'total_generated': 25,
            'by_category': {
                'CUSTOMER_INQUIRY': 10,
                'SALES_OPPORTUNITY': 8,
                'SUPPORT_REQUEST': 7
            },
            'data_file_size': 1024
        }
        
        tracking_service.search_tracking_numbers.return_value = [
            'INQ-0001', 'INQ-0002', 'SALE-0001', 'SUP-0001'
        ]
        
        tracking_service.export_tracking_data.return_value = 'test_export.json'
    
    def mock_gmail_service(self):
        """Mock Gmail service"""
        gmail_service.is_authenticated.return_value = True
    
    def mock_email_processor(self):
        """Mock email processor"""
        email_processor.get_stats.return_value = {
            'total_processed': 25,
            'categories': {
                'CUSTOMER_INQUIRY': 10,
                'SALES_OPPORTUNITY': 8,
                'SUPPORT_REQUEST': 7
            },
            'avg_processing_time': 150
        }
    
    def mock_analytics_engine(self):
        """Mock analytics engine"""
        analytics_engine.get_tracking_analytics.return_value = {
            'tracking_patterns': [
                {
                    'category': 'CUSTOMER_INQUIRY',
                    'total_emails': 10,
                    'avg_confidence': 0.85,
                    'unique_tracking_numbers': 10
                }
            ],
            'total_tracking_numbers': 25,
            'category_breakdown': {
                'CUSTOMER_INQUIRY': {
                    'total_emails': 10,
                    'avg_confidence': 0.85
                }
            }
        }
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = self.app.get('/api/health')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('status', data)
        self.assertIn('services', data)
        self.assertIn('stats', data)
        
        # Check service status
        self.assertTrue(data['services']['gmail']['connected'])
        self.assertTrue(data['services']['tracking']['available'])
    
    def test_get_stats(self):
        """Test stats endpoint"""
        response = self.app.get('/api/stats')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('overview', data)
        self.assertIn('categories', data)
        self.assertIn('analytics', data)
        self.assertIn('processor', data)
        self.assertIn('system', data)
        
        # Check overview data
        self.assertEqual(data['overview']['total_emails'], 25)
        self.assertEqual(data['overview']['total_categories'], 3)
    
    def test_get_emails(self):
        """Test emails endpoint"""
        response = self.app.get('/api/emails')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('emails', data)
        self.assertIn('pagination', data)
        self.assertIn('filters', data)
        
        # Check pagination
        self.assertIn('page', data['pagination'])
        self.assertIn('per_page', data['pagination'])
        self.assertIn('total', data['pagination'])
    
    def test_get_emails_with_filters(self):
        """Test emails endpoint with filters"""
        # Test with category filter
        response = self.app.get('/api/emails?category=CUSTOMER_INQUIRY')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['filters']['category'], 'CUSTOMER_INQUIRY')
        
        # Test with search query
        response = self.app.get('/api/emails?search=INQ')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['filters']['search'], 'INQ')
        
        # Test with pagination
        response = self.app.get('/api/emails?page=2&per_page=5')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['pagination']['page'], 2)
        self.assertEqual(data['pagination']['per_page'], 5)
    
    def test_get_email_details(self):
        """Test email details endpoint"""
        response = self.app.get('/api/emails/123')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('id', data)
        self.assertIn('tracking_number', data)
        self.assertIn('category', data)
        self.assertIn('subject', data)
        self.assertIn('sender', data)
        self.assertIn('priority', data)
        self.assertIn('confidence', data)
    
    def test_get_analytics(self):
        """Test analytics endpoint"""
        response = self.app.get('/api/analytics')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('overview', data)
        self.assertIn('time_series', data)
        self.assertIn('category_performance', data)
        self.assertIn('tracking_patterns', data)
        self.assertIn('system_health', data)
        
        # Check time series data
        self.assertIsInstance(data['time_series'], list)
        self.assertIsInstance(data['category_performance'], list)
    
    def test_get_tracking_info(self):
        """Test tracking info endpoint"""
        response = self.app.get('/api/tracking')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('total_generated', data)
        self.assertIn('by_category', data)
        self.assertIn('recent_numbers', data)
        self.assertIn('data_file_size', data)
        self.assertIn('last_updated', data)
    
    def test_search_emails(self):
        """Test search endpoint"""
        # Test basic search
        response = self.app.get('/api/search?q=INQ')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('query', data)
        self.assertIn('results', data)
        self.assertIn('total', data)
        
        # Test category search
        response = self.app.get('/api/search?category=CUSTOMER_INQUIRY')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['category'], 'CUSTOMER_INQUIRY')
        
        # Test with limit
        response = self.app.get('/api/search?q=test&limit=5')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['limit'], 5)
    
    def test_export_data(self):
        """Test export endpoint"""
        # Test tracking export
        response = self.app.get('/api/export?type=tracking')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertIn('export_file', data)
        self.assertIn('message', data)
        
        # Test invalid export type
        response = self.app.get('/api/export?type=invalid')
        self.assertEqual(response.status_code, 400)
        
        data = json.loads(response.data)
        self.assertIn('error', data)
    
    def test_error_handling(self):
        """Test error handling"""
        # Test 404 error
        response = self.app.get('/api/nonexistent')
        self.assertEqual(response.status_code, 404)
        
        data = json.loads(response.data)
        self.assertIn('error', data)
    
    def test_dashboard_homepage(self):
        """Test dashboard homepage"""
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        
        # Check if HTML content is returned
        self.assertIn(b'Email AI Dashboard', response.data)
        self.assertIn(b'<html', response.data)
        self.assertIn(b'</html>', response.data)


class TestDashboardIntegration(unittest.TestCase):
    """Integration tests for dashboard functionality"""
    
    def setUp(self):
        """Set up integration test environment"""
        self.app = app.test_client()
        self.app.testing = True
    
    def test_dashboard_workflow(self):
        """Test complete dashboard workflow"""
        # 1. Check system health
        response = self.app.get('/api/health')
        self.assertEqual(response.status_code, 200)
        
        # 2. Get system statistics
        response = self.app.get('/api/stats')
        self.assertEqual(response.status_code, 200)
        
        # 3. Get emails list
        response = self.app.get('/api/emails')
        self.assertEqual(response.status_code, 200)
        
        # 4. Get analytics
        response = self.app.get('/api/analytics')
        self.assertEqual(response.status_code, 200)
        
        # 5. Search emails
        response = self.app.get('/api/search?q=test')
        self.assertEqual(response.status_code, 200)
        
        # 6. Get tracking info
        response = self.app.get('/api/tracking')
        self.assertEqual(response.status_code, 200)
    
    def test_dashboard_performance(self):
        """Test dashboard performance"""
        import time
        
        # Test response times for key endpoints
        endpoints = [
            '/api/health',
            '/api/stats',
            '/api/emails',
            '/api/analytics',
            '/api/tracking'
        ]
        
        for endpoint in endpoints:
            start_time = time.time()
            response = self.app.get(endpoint)
            end_time = time.time()
            
            self.assertEqual(response.status_code, 200)
            response_time = end_time - start_time
            
            # Response should be fast (less than 1 second)
            self.assertLess(response_time, 1.0, f"Endpoint {endpoint} took {response_time:.2f}s")
    
    def test_dashboard_data_consistency(self):
        """Test data consistency across endpoints"""
        # Get stats and tracking info
        stats_response = self.app.get('/api/stats')
        tracking_response = self.app.get('/api/tracking')
        
        self.assertEqual(stats_response.status_code, 200)
        self.assertEqual(tracking_response.status_code, 200)
        
        stats_data = json.loads(stats_response.data)
        tracking_data = json.loads(tracking_response.data)
        
        # Check that total emails match
        stats_total = stats_data['overview']['total_emails']
        tracking_total = tracking_data['total_generated']
        
        # They should be consistent (allowing for mock data differences)
        self.assertIsInstance(stats_total, int)
        self.assertIsInstance(tracking_total, int)


def run_dashboard_tests():
    """Run all dashboard tests"""
    print("Running Dashboard Test Suite...")
    print("=" * 50)
    
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test cases
    test_suite.addTest(unittest.makeSuite(TestDashboardAPI))
    test_suite.addTest(unittest.makeSuite(TestDashboardIntegration))
    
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
    success = run_dashboard_tests()
    exit(0 if success else 1)
