#!/usr/bin/env python3
"""
Test Analytics Endpoint - Check if the analytics endpoint is working
"""

import requests
import json
import time

def test_analytics_endpoint():
    """Test the analytics endpoint specifically"""
    print("🧪 Testing Analytics Endpoint")
    print("=" * 40)
    
    base_url = "http://localhost:5000"
    
    try:
        print("1. Testing /api/real-analytics endpoint...")
        start_time = time.time()
        
        response = requests.get(f"{base_url}/api/real-analytics", timeout=10)
        
        end_time = time.time()
        response_time = end_time - start_time
        
        print(f"   Status: {response.status_code}")
        print(f"   Response time: {response_time:.2f} seconds")
        
        if response.status_code == 200:
            data = response.json()
            print("   ✅ Analytics endpoint working")
            print(f"   📊 Keys: {list(data.keys())}")
            print(f"   📈 Categories: {len(data.get('categories', []))}")
            print(f"   📊 Overview: {data.get('overview', {})}")
            print(f"   📈 Time series: {len(data.get('time_series', []))}")
            
            # Check if data structure is correct
            if 'overview' in data and 'categories' in data:
                print("   ✅ Data structure looks correct")
            else:
                print("   ❌ Data structure missing required fields")
                
        else:
            print(f"   ❌ Analytics endpoint failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except requests.exceptions.Timeout:
        print("   ❌ Request timed out - endpoint is too slow")
    except requests.exceptions.ConnectionError:
        print("   ❌ Connection error - dashboard might be down")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n2. Testing /api/real-emails endpoint...")
    try:
        response = requests.get(f"{base_url}/api/real-emails", timeout=5)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Emails endpoint working - {len(data.get('emails', []))} emails")
        else:
            print(f"   ❌ Emails endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Emails endpoint error: {e}")
    
    print("\n🎯 Diagnosis:")
    print("   If analytics endpoint is slow/timing out:")
    print("   1. The dashboard JavaScript will fail to load data")
    print("   2. This causes the blank dashboard")
    print("   3. Check browser console (F12) for timeout errors")
    
    return True

if __name__ == "__main__":
    test_analytics_endpoint()
