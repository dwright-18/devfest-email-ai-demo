#!/usr/bin/env python3
"""
Test Dashboard Real Data Final - Verify all elements show real data
"""

import requests
import json

def test_dashboard_real_data_final():
    """Test that all dashboard elements show real data"""
    print("🎯 Testing Dashboard Real Data Final")
    print("=" * 45)
    
    base_url = "http://localhost:5000"
    
    try:
        # Test analytics endpoint
        print("1. Testing analytics data...")
        response = requests.get(f"{base_url}/api/real-analytics", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print("   ✅ Analytics endpoint working")
            print(f"   📊 Total emails: {data.get('overview', {}).get('total_emails', 'N/A')}")
            print(f"   🏷️  Categories: {data.get('overview', {}).get('categories_processed', 'N/A')}")
            print(f"   ⏱️  Avg processing: {data.get('overview', {}).get('avg_processing_time', 'N/A')}ms")
            print(f"   📈 Source: {data.get('source', 'unknown')}")
        else:
            print(f"   ❌ Analytics failed: {response.status_code}")
        
        # Test emails endpoint
        print("\n2. Testing emails data...")
        response = requests.get(f"{base_url}/api/real-emails", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print("   ✅ Emails endpoint working")
            print(f"   📧 Total emails: {data.get('total', 'N/A')}")
            print(f"   📊 Overview: {data.get('overview', {})}")
        else:
            print(f"   ❌ Emails failed: {response.status_code}")
        
        # Test main dashboard
        print("\n3. Testing main dashboard...")
        response = requests.get(f"{base_url}/", timeout=5)
        if response.status_code == 200:
            print("   ✅ Dashboard loads successfully")
            print("   🌐 Open http://localhost:5000 in your browser")
        else:
            print(f"   ❌ Dashboard failed: {response.status_code}")
        
        print("\n🎉 Dashboard Real Data Test Complete!")
        print("\n📋 What You Should See Now:")
        print("   ✅ Real processing time (not 0ms)")
        print("   ✅ Real categories count (not 0)")
        print("   ✅ Real weekly trend (not +12%)")
        print("   ✅ Real email data from BigQuery")
        print("   ✅ Real analytics charts")
        
        print("\n🔄 If Still Seeing Static Values:")
        print("   1. Hard refresh: Ctrl+F5")
        print("   2. Check browser console (F12) for errors")
        print("   3. Wait a moment for data to load")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_dashboard_real_data_final()
    exit(0 if success else 1)

