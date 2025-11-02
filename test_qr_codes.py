#!/usr/bin/env python3
"""
QR Code Test Script
Tests the QR code functionality for the Email AI Dashboard
"""

import os
import sys
import subprocess
import requests
import time
from pathlib import Path

def test_qr_dependencies():
    """Test if QR code dependencies are installed"""
    print("🧪 Testing QR code dependencies...")
    
    try:
        import qrcode
        from PIL import Image
        print("✅ QR code dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependencies: {e}")
        print("Run: python setup_qr_codes.py")
        return False

def test_qr_generation():
    """Test QR code generation"""
    print("🧪 Testing QR code generation...")
    
    try:
        from generate_qr_codes import generate_dashboard_qr_codes
        
        # Generate QR codes
        qr_codes = generate_dashboard_qr_codes(port=5000, output_dir="test_qr_codes")
        
        if qr_codes:
            print(f"✅ Generated {len(qr_codes)} QR codes")
            for qr in qr_codes:
                print(f"   - {qr['type']}: {qr['file']}")
            return True
        else:
            print("❌ No QR codes generated")
            return False
            
    except Exception as e:
        print(f"❌ QR code generation failed: {e}")
        return False

def test_dashboard_qr_api():
    """Test dashboard QR code API"""
    print("🧪 Testing dashboard QR code API...")
    
    try:
        # Start dashboard in background (if not already running)
        print("   Starting dashboard...")
        dashboard_process = subprocess.Popen([
            sys.executable, "start_dashboard.py"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Wait for dashboard to start
        time.sleep(5)
        
        # Test QR code API endpoint
        response = requests.get("http://localhost:5000/api/qr-codes", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success') and 'qr_codes' in data:
                print("✅ Dashboard QR code API working")
                print(f"   Generated QR codes for: {list(data['qr_codes'].keys())}")
                return True
            else:
                print("❌ Invalid API response")
                return False
        else:
            print(f"❌ API request failed: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to dashboard (is it running?)")
        return False
    except Exception as e:
        print(f"❌ API test failed: {e}")
        return False
    finally:
        # Clean up dashboard process
        try:
            dashboard_process.terminate()
            dashboard_process.wait(timeout=5)
        except:
            pass

def test_dashboard_integration():
    """Test QR codes in dashboard interface"""
    print("🧪 Testing dashboard QR code integration...")
    
    try:
        response = requests.get("http://localhost:5000/", timeout=10)
        
        if response.status_code == 200:
            html_content = response.text
            if 'qr_codes' in html_content and 'qrcode' in html_content.lower():
                print("✅ QR codes integrated in dashboard")
                return True
            else:
                print("❌ QR codes not found in dashboard HTML")
                return False
        else:
            print(f"❌ Dashboard request failed: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to dashboard")
        return False
    except Exception as e:
        print(f"❌ Dashboard integration test failed: {e}")
        return False

def cleanup_test_files():
    """Clean up test files"""
    print("🧹 Cleaning up test files...")
    
    test_dir = Path("test_qr_codes")
    if test_dir.exists():
        import shutil
        shutil.rmtree(test_dir)
        print("✅ Test files cleaned up")

def main():
    """Main test function"""
    print("🎯 QR Code Functionality Test")
    print("=" * 40)
    
    tests_passed = 0
    total_tests = 4
    
    # Test 1: Dependencies
    if test_qr_dependencies():
        tests_passed += 1
    
    # Test 2: QR Code Generation
    if test_qr_generation():
        tests_passed += 1
    
    # Test 3: Dashboard API
    if test_dashboard_qr_api():
        tests_passed += 1
    
    # Test 4: Dashboard Integration
    if test_dashboard_integration():
        tests_passed += 1
    
    # Cleanup
    cleanup_test_files()
    
    # Results
    print("\n" + "=" * 40)
    print(f"📊 Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        print("✅ All tests passed! QR code functionality is working.")
        print("\n📋 Next steps:")
        print("1. Run: python generate_qr_codes.py")
        print("2. Start dashboard: python start_dashboard.py")
        print("3. Share QR codes with your audience")
    else:
        print("❌ Some tests failed. Check the errors above.")
        print("\n🔧 Troubleshooting:")
        print("1. Install dependencies: python setup_qr_codes.py")
        print("2. Check network connectivity")
        print("3. Verify dashboard is running")
    
    return 0 if tests_passed == total_tests else 1

if __name__ == "__main__":
    exit(main())
