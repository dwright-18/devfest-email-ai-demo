#!/usr/bin/env python3
"""
Diagnose Dashboard Update Issue
Checks why dashboard isn't showing emails
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def check_bigquery_data():
    """Check if there's data in BigQuery"""
    print("=" * 60)
    print("1. Checking BigQuery Data")
    print("=" * 60)
    
    try:
        from analytics import AnalyticsEngine
        
        analytics = AnalyticsEngine(project_id="devfest-demo-473414")
        
        # Query for email count
        query = """
        SELECT COUNT(*) as count
        FROM `devfest-demo-473414.email_analytics.email_processing`
        """
        
        results = analytics.bigquery_service.client.query(query).result()
        for row in results:
            count = row.count
            print(f"✅ BigQuery has {count} processed emails")
            return count > 0
    except Exception as e:
        print(f"❌ Error checking BigQuery: {e}")
        return False

def check_tracking_service():
    """Check tracking service data"""
    print("\n" + "=" * 60)
    print("2. Checking Tracking Service (Local Data)")
    print("=" * 60)
    
    try:
        from services.tracking_service import TrackingService
        
        tracking = TrackingService(data_dir="dashboard_data")
        stats = tracking.get_tracking_stats()
        
        total = stats.get('total_generated', 0)
        by_category = stats.get('by_category', {})
        
        print(f"✅ Tracking service has {total} tracking numbers")
        if by_category:
            print("   Categories:")
            for cat, count in by_category.items():
                print(f"      - {cat}: {count}")
        
        return total > 0
    except Exception as e:
        print(f"❌ Error checking tracking service: {e}")
        return False

def check_email_processor():
    """Check if email processor can run"""
    print("\n" + "=" * 60)
    print("3. Checking Email Processor")
    print("=" * 60)
    
    try:
        from processor import EmailProcessor
        from services.gmail_service import GmailService
        
        processor = EmailProcessor(project_id="devfest-demo-473414")
        print("✅ Email processor initialized")
        
        # Check Gmail authentication
        gmail = GmailService()
        if gmail.is_authenticated():
            print("✅ Gmail is authenticated")
        else:
            print("⚠️  Gmail is NOT authenticated")
            print("   Run: python test_gmail_auth.py")
            return False
        
        # Check if processor is ready
        if processor.is_ready():
            print("✅ Processor is ready to process emails")
            return True
        else:
            print("❌ Processor is not ready")
            return False
            
    except Exception as e:
        print(f"❌ Error checking processor: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_dashboard_endpoints():
    """Check dashboard API endpoints"""
    print("\n" + "=" * 60)
    print("4. Checking Dashboard Endpoints")
    print("=" * 60)
    
    try:
        import requests
        
        # Check if dashboard is running
        try:
            response = requests.get("http://localhost:5000/api/health", timeout=2)
            if response.status_code == 200:
                print("✅ Dashboard is running")
                health = response.json()
                print(f"   Gmail connected: {health.get('services', {}).get('gmail', {}).get('connected', False)}")
            else:
                print(f"⚠️  Dashboard returned status {response.status_code}")
                return False
        except requests.exceptions.ConnectionError:
            print("❌ Dashboard is not running")
            print("   Start it with: python start_dashboard.py")
            return False
        
        # Check real-emails endpoint
        try:
            response = requests.get("http://localhost:5000/api/real-emails", timeout=5)
            if response.status_code == 200:
                data = response.json()
                email_count = len(data.get('emails', []))
                print(f"✅ /api/real-emails endpoint working - found {email_count} emails")
                return True
            else:
                print(f"⚠️  /api/real-emails returned status {response.status_code}")
                print(f"   Response: {response.text[:200]}")
                return False
        except Exception as e:
            print(f"❌ Error checking /api/real-emails: {e}")
            return False
            
    except ImportError:
        print("⚠️  requests library not available")
        print("   Install with: pip install requests")
        return None

def main():
    """Run all diagnostics"""
    print("\n" + "🔍 DIAGNOSING DASHBOARD UPDATE ISSUE" + "\n")
    
    results = {
        'bigquery_has_data': check_bigquery_data(),
        'tracking_has_data': check_tracking_service(),
        'processor_ready': check_email_processor(),
        'dashboard_running': check_dashboard_endpoints()
    }
    
    print("\n" + "=" * 60)
    print("DIAGNOSIS SUMMARY")
    print("=" * 60)
    
    if not results.get('bigquery_has_data'):
        print("\n❌ ISSUE FOUND: No emails in BigQuery")
        print("\n   SOLUTION: You need to process emails first!")
        print("   1. Run: python run_demo.py")
        print("   2. This will process emails from your Gmail inbox")
        print("   3. Processed emails will be stored in BigQuery")
        print("   4. The dashboard will then show the processed emails")
        return
    
    if not results.get('processor_ready'):
        print("\n⚠️  ISSUE: Email processor is not ready")
        print("\n   SOLUTION:")
        print("   1. Ensure Gmail is authenticated: python test_gmail_auth.py")
        print("   2. Then run: python run_demo.py")
        return
    
    if results.get('bigquery_has_data') and results.get('dashboard_running'):
        print("\n✅ Everything looks good!")
        print("   - BigQuery has data")
        print("   - Dashboard is running")
        print("\n   If dashboard still isn't showing emails:")
        print("   1. Check browser console for JavaScript errors")
        print("   2. Try refreshing the dashboard page")
        print("   3. Check if dashboard is using the correct API endpoint")
    else:
        print("\n⚠️  Some components need attention")
        print("   Check the output above for details")

if __name__ == "__main__":
    main()

