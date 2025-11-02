#!/usr/bin/env python3
"""
Diagnose Dashboard Issue - Comprehensive check of what's causing the blank dashboard
"""

import requests
import json
import time
import sys

def diagnose_dashboard():
    """Comprehensive diagnosis of dashboard issues"""
    print("🔍 Diagnosing Dashboard Issues")
    print("=" * 50)
    
    base_url = "http://localhost:5000"
    
    # Test 1: Check if dashboard is accessible
    print("1. Testing dashboard accessibility...")
    try:
        response = requests.get(f"{base_url}/", timeout=5)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ Dashboard page loads")
            content_length = len(response.text)
            print(f"   📄 Content length: {content_length} characters")
            
            # Check for key elements
            if "Email AI Dashboard" in response.text:
                print("   ✅ Dashboard title found")
            else:
                print("   ❌ Dashboard title missing")
                
            if "dashboard.js" in response.text or "script" in response.text:
                print("   ✅ JavaScript found")
            else:
                print("   ❌ JavaScript missing")
                
        else:
            print(f"   ❌ Dashboard failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Dashboard not accessible: {e}")
        return False
    
    # Test 2: Check API endpoints
    print("\n2. Testing API endpoints...")
    endpoints = [
        ('/api/real-emails', 'emails'),
        ('/api/real-analytics', 'analytics'),
        ('/api/stats', 'stats')
    ]
    
    for endpoint, name in endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint}", timeout=3)
            print(f"   {endpoint}: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"      ✅ {name} data available")
                if 'emails' in data:
                    print(f"      📧 Emails: {len(data['emails'])}")
                if 'categories' in data:
                    print(f"      🏷️  Categories: {len(data['categories'])}")
                if 'overview' in data:
                    print(f"      📊 Overview: {data['overview']}")
            else:
                print(f"      ❌ {name} failed: {response.status_code}")
        except Exception as e:
            print(f"      ❌ {name} error: {str(e)[:50]}...")
    
    # Test 3: Check JavaScript console errors
    print("\n3. Checking for JavaScript issues...")
    print("   📋 Open browser console (F12) and look for:")
    print("      - Network errors (red entries)")
    print("      - JavaScript errors (red text)")
    print("      - Failed API calls")
    print("      - CORS errors")
    
    # Test 4: Check data structure compatibility
    print("\n4. Testing data structure compatibility...")
    try:
        # Test real-emails endpoint
        response = requests.get(f"{base_url}/api/real-emails", timeout=3)
        if response.status_code == 200:
            data = response.json()
            print("   📧 Real-emails structure:")
            print(f"      Keys: {list(data.keys())}")
            if data.get('emails'):
                print(f"      First email keys: {list(data['emails'][0].keys())}")
                print(f"      Sample email: {data['emails'][0].get('subject', 'N/A')}")
            else:
                print("      ❌ No emails in response")
        
        # Test real-analytics endpoint
        response = requests.get(f"{base_url}/api/real-analytics", timeout=3)
        if response.status_code == 200:
            data = response.json()
            print("   📊 Real-analytics structure:")
            print(f"      Keys: {list(data.keys())}")
            if data.get('categories'):
                print(f"      Categories: {len(data['categories'])}")
            if data.get('overview'):
                print(f"      Overview: {data['overview']}")
        else:
            print("   ❌ Real-analytics failed")
            
    except Exception as e:
        print(f"   ❌ Data structure test failed: {e}")
    
    # Test 5: Check for common issues
    print("\n5. Common issues checklist:")
    print("   🔍 Possible causes of blank dashboard:")
    print("      - JavaScript errors in browser console")
    print("      - API endpoints returning wrong data structure")
    print("      - CORS issues")
    print("      - Network connectivity problems")
    print("      - Browser cache issues")
    print("      - Missing JavaScript dependencies")
    
    print("\n6. Troubleshooting steps:")
    print("   🛠️  Try these solutions:")
    print("      1. Open browser console (F12) and check for errors")
    print("      2. Hard refresh: Ctrl+Shift+R or Ctrl+F5")
    print("      3. Clear browser cache")
    print("      4. Try incognito/private browsing mode")
    print("      5. Check if JavaScript is enabled")
    print("      6. Try a different browser")
    
    print("\n🎯 Next steps:")
    print("   1. Open http://localhost:5000 in your browser")
    print("   2. Press F12 to open developer tools")
    print("   3. Look at the Console tab for errors")
    print("   4. Look at the Network tab for failed requests")
    print("   5. Report any errors you see")
    
    return True

if __name__ == "__main__":
    diagnose_dashboard()
