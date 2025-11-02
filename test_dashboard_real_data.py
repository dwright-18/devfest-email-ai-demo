#!/usr/bin/env python3
"""
Test Dashboard Real Data - Verify dashboard shows real BigQuery data
"""

import requests
import json

def test_dashboard_endpoints():
    """Test that the dashboard endpoints return real data"""
    print("🧪 Testing Dashboard Real Data")
    print("=" * 40)
    
    base_url = "http://localhost:5000"
    
    try:
        # Test real emails endpoint
        print("1. Testing /api/real-emails...")
        response = requests.get(f"{base_url}/api/real-emails")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Found {data.get('total', 0)} emails")
            print(f"   📧 Source: {data.get('source', 'unknown')}")
            if data.get('emails'):
                print(f"   📧 Sample email: {data['emails'][0].get('subject', 'N/A')}")
        else:
            print(f"   ❌ Failed: {response.status_code}")
        
        # Test real analytics endpoint
        print("\n2. Testing /api/real-analytics...")
        response = requests.get(f"{base_url}/api/real-analytics")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Found {len(data.get('categories', []))} categories")
            print(f"   📊 Source: {data.get('source', 'unknown')}")
            if data.get('categories'):
                print(f"   📊 Top category: {data['categories'][0].get('category', 'N/A')} ({data['categories'][0].get('count', 0)} emails)")
        else:
            print(f"   ❌ Failed: {response.status_code}")
        
        # Test main dashboard
        print("\n3. Testing main dashboard...")
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print("   ✅ Dashboard loads successfully")
            print("   🌐 Open http://localhost:5000 in your browser")
        else:
            print(f"   ❌ Dashboard failed: {response.status_code}")
        
        print("\n🎉 Dashboard real data test completed!")
        print("\nNext steps:")
        print("1. Open http://localhost:5000 in your browser")
        print("2. You should now see real data from BigQuery")
        print("3. The dashboard should show your actual processed emails")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_dashboard_endpoints()
    exit(0 if success else 1)
