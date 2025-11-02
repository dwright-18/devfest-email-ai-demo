#!/usr/bin/env python3
"""
Test Browser Dashboard - Simple test to verify dashboard is accessible
"""

import requests
import time

def test_browser_dashboard():
    """Test that the dashboard is accessible via browser"""
    print("🌐 Testing Browser Dashboard Access")
    print("=" * 40)
    
    base_url = "http://localhost:5000"
    
    try:
        # Test main dashboard page
        print("1. Testing main dashboard page...")
        response = requests.get(f"{base_url}/", timeout=10)
        if response.status_code == 200:
            print("   ✅ Dashboard page loads successfully")
            print("   📄 Content length:", len(response.text))
            if "Email AI Dashboard" in response.text:
                print("   ✅ Dashboard title found")
            else:
                print("   ⚠️  Dashboard title not found")
        else:
            print(f"   ❌ Dashboard failed: {response.status_code}")
            return False
        
        # Test API endpoints
        print("\n2. Testing API endpoints...")
        endpoints = ['/api/real-emails', '/api/real-analytics']
        
        for endpoint in endpoints:
            try:
                response = requests.get(f"{base_url}{endpoint}", timeout=5)
                if response.status_code == 200:
                    print(f"   ✅ {endpoint} - OK")
                else:
                    print(f"   ❌ {endpoint} - {response.status_code}")
            except Exception as e:
                print(f"   ⚠️  {endpoint} - {str(e)[:50]}...")
        
        print("\n🎉 Dashboard is accessible!")
        print("\n📋 Instructions:")
        print("1. Open your web browser")
        print("2. Go to: http://localhost:5000")
        print("3. You should see the Email AI Dashboard")
        print("4. If you see blank content, try Ctrl+F5 to refresh")
        print("5. The dashboard should show real data from BigQuery")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_browser_dashboard()
    exit(0 if success else 1)
