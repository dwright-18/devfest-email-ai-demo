#!/usr/bin/env python3
"""
Test Template Fix - Verify the dashboard template is found
"""

import requests
import time

def test_template_fix():
    """Test if the template fix resolved the issue"""
    print("🔧 Testing Template Fix")
    print("=" * 30)
    
    base_url = "http://localhost:5000"
    
    try:
        print("1. Testing dashboard page...")
        response = requests.get(f"{base_url}/", timeout=10)
        
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            print("   ✅ Dashboard loads successfully!")
            print("   📄 Content length:", len(response.text))
            
            # Check for key elements
            if "Email AI Dashboard" in response.text:
                print("   ✅ Dashboard title found")
            else:
                print("   ❌ Dashboard title missing")
                
            if "dashboard" in response.text.lower():
                print("   ✅ Dashboard content found")
            else:
                print("   ❌ Dashboard content missing")
                
            print("\n🎉 Template fix successful!")
            print("   🌐 Open http://localhost:5000 in your browser")
            print("   📊 You should see the Email AI Dashboard")
            
        elif response.status_code == 500:
            print("   ❌ Server error - template still not found")
            print("   📋 Check the error details in browser")
            
        else:
            print(f"   ❌ Unexpected status: {response.status_code}")
            
    except requests.exceptions.Timeout:
        print("   ⚠️  Request timeout - dashboard may be slow")
        print("   🔄 Try refreshing the page in browser")
    except requests.exceptions.ConnectionError:
        print("   ❌ Connection error - dashboard not running")
        print("   🚀 Start dashboard with: python start_dashboard.py")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n📋 Next Steps:")
    print("   1. Open http://localhost:5000 in your browser")
    print("   2. You should see the Email AI Dashboard (not the error)")
    print("   3. If still seeing TemplateNotFound error, the fix didn't work")
    print("   4. If seeing dashboard but it's blank, that's the data loading issue")

if __name__ == "__main__":
    test_template_fix()
