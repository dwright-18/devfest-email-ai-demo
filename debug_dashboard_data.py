#!/usr/bin/env python3
"""
Debug Dashboard Data - Check what the endpoints actually return
"""

import requests
import json

def debug_endpoints():
    """Debug what the dashboard endpoints return"""
    print("🔍 Debugging Dashboard Data")
    print("=" * 40)
    
    base_url = "http://localhost:5000"
    
    try:
        # Test real emails endpoint
        print("1. /api/real-emails response:")
        response = requests.get(f"{base_url}/api/real-emails")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Keys: {list(data.keys())}")
            print(f"   Total: {data.get('total', 'N/A')}")
            print(f"   Emails count: {len(data.get('emails', []))}")
            if data.get('emails'):
                print(f"   First email keys: {list(data['emails'][0].keys())}")
                print(f"   First email: {data['emails'][0]}")
        else:
            print(f"   Error: {response.text}")
        
        print("\n" + "="*50)
        
        # Test real analytics endpoint
        print("2. /api/real-analytics response:")
        response = requests.get(f"{base_url}/api/real-analytics")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Keys: {list(data.keys())}")
            print(f"   Categories count: {len(data.get('categories', []))}")
            print(f"   Time series count: {len(data.get('time_series', []))}")
            if data.get('categories'):
                print(f"   First category: {data['categories'][0]}")
        else:
            print(f"   Error: {response.text}")
        
        print("\n" + "="*50)
        
        # Test original stats endpoint for comparison
        print("3. /api/stats response (for comparison):")
        response = requests.get(f"{base_url}/api/stats")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Keys: {list(data.keys())}")
            print(f"   Total emails: {data.get('total_emails', 'N/A')}")
            print(f"   Category breakdown count: {len(data.get('category_breakdown', []))}")
        else:
            print(f"   Error: {response.text}")
        
        print("\n🎯 Analysis:")
        print("- Check if the data structures match what JavaScript expects")
        print("- Look for missing fields or different field names")
        print("- Compare with original endpoints to see the difference")
        
    except Exception as e:
        print(f"\n❌ Debug failed: {e}")

if __name__ == "__main__":
    debug_endpoints()
