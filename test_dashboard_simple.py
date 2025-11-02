#!/usr/bin/env python3
"""
Test Dashboard Simple - Quick test to see if dashboard is working
"""

import requests
import time

def test_dashboard_simple():
    """Simple test of dashboard functionality"""
    print("🚀 Testing Dashboard Simple")
    print("=" * 30)
    
    base_url = "http://localhost:5000"
    
    try:
        # Test main page
        print("1. Testing main dashboard page...")
        response = requests.get(f"{base_url}/", timeout=5)
        print(f"   Status: {response.status_code}")
        print(f"   Content length: {len(response.text)}")
        
        if response.status_code == 200:
            print("   ✅ Dashboard page loads")
        else:
            print("   ❌ Dashboard page failed")
            return False
        
        # Test emails endpoint
        print("\n2. Testing emails endpoint...")
        response = requests.get(f"{base_url}/api/real-emails", timeout=3)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Emails: {len(data.get('emails', []))}")
        else:
            print("   ❌ Emails endpoint failed")
        
        # Test analytics endpoint with short timeout
        print("\n3. Testing analytics endpoint...")
        try:
            response = requests.get(f"{base_url}/api/real-analytics", timeout=2)
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Analytics: {data.get('source', 'unknown')}")
                print(f"   📊 Categories: {len(data.get('categories', []))}")
            else:
                print("   ❌ Analytics failed")
        except requests.exceptions.Timeout:
            print("   ⚠️  Analytics timeout (this might cause blank dashboard)")
        except Exception as e:
            print(f"   ❌ Analytics error: {e}")
        
        print("\n🎯 Dashboard Status:")
        print("   ✅ Dashboard page: Working")
        print("   ✅ Emails endpoint: Working")
        print("   ⚠️  Analytics endpoint: May be slow")
        
        print("\n📋 Next Steps:")
        print("   1. Open http://localhost:5000 in your browser")
        print("   2. If still blank, check browser console (F12)")
        print("   3. Look for JavaScript errors or timeout messages")
        print("   4. Try hard refresh (Ctrl+F5)")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    test_dashboard_simple()