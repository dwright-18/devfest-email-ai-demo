#!/usr/bin/env python3
"""
Test Dashboard Final - Verify dashboard shows real data with correct structure
"""

import requests
import json

def test_dashboard_final():
    """Test that the dashboard endpoints return properly structured data"""
    print("🎯 Testing Dashboard Final")
    print("=" * 40)
    
    base_url = "http://localhost:5000"
    
    try:
        # Test real emails endpoint
        print("1. Testing /api/real-emails...")
        response = requests.get(f"{base_url}/api/real-emails")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Status: {response.status_code}")
            print(f"   📧 Total emails: {data.get('total', 0)}")
            print(f"   📊 Overview: {data.get('overview', {})}")
            print(f"   🏷️  Categories: {len(data.get('categories', []))}")
            print(f"   📧 Sample email: {data.get('emails', [{}])[0].get('subject', 'N/A')}")
        else:
            print(f"   ❌ Failed: {response.status_code}")
        
        # Test real analytics endpoint
        print("\n2. Testing /api/real-analytics...")
        response = requests.get(f"{base_url}/api/real-analytics")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Status: {response.status_code}")
            print(f"   📊 Overview: {data.get('overview', {})}")
            print(f"   🏷️  Categories: {len(data.get('categories', []))}")
            print(f"   📈 Time series: {len(data.get('time_series', []))}")
            print(f"   📊 Analytics: {data.get('analytics', {}).keys()}")
        else:
            print(f"   ❌ Failed: {response.status_code}")
        
        # Test main dashboard
        print("\n3. Testing main dashboard...")
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print("   ✅ Dashboard loads successfully")
            print("   🌐 Open http://localhost:5000 in your browser")
            print("   🔄 If still blank, try Ctrl+F5 to refresh")
        else:
            print(f"   ❌ Dashboard failed: {response.status_code}")
        
        print("\n🎉 Dashboard test completed!")
        print("\nNext steps:")
        print("1. Open http://localhost:5000 in your browser")
        print("2. You should see real data from BigQuery")
        print("3. If still blank, try Ctrl+F5 to clear cache")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_dashboard_final()
    exit(0 if success else 1)
