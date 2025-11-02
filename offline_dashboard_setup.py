#!/usr/bin/env python3
"""
Offline Dashboard Setup
Creates a standalone dashboard that works without internet
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime, timedelta

def create_offline_dashboard():
    """Create offline dashboard with sample data"""
    print("🔌 Creating Offline Dashboard Mode")
    print("=" * 40)
    
    # Create offline data directory
    offline_dir = Path("offline_dashboard")
    offline_dir.mkdir(exist_ok=True)
    
    # Generate sample data
    sample_data = {
        "emails": generate_sample_emails(),
        "analytics": generate_sample_analytics(),
        "system_status": {
            "status": "offline_mode",
            "timestamp": datetime.now().isoformat(),
            "mode": "standalone"
        }
    }
    
    # Save sample data
    with open(offline_dir / "sample_data.json", "w") as f:
        json.dump(sample_data, f, indent=2)
    
    print("✅ Offline dashboard data created")
    print(f"📁 Data saved to: {offline_dir.absolute()}")
    
    return offline_dir

def generate_sample_emails():
    """Generate sample email data"""
    emails = []
    categories = ["CUSTOMER_INQUIRY", "SALES_OPPORTUNITY", "SUPPORT_REQUEST", "FEEDBACK"]
    priorities = ["HIGH", "MEDIUM", "LOW"]
    
    for i in range(50):
        email = {
            "id": f"email_{i+1}",
            "tracking_number": f"INQ-{str(i+1).zfill(4)}",
            "category": categories[i % len(categories)],
            "subject": f"Sample Email Subject {i+1}",
            "sender": f"user{i+1}@example.com",
            "date": (datetime.now() - timedelta(hours=i)).isoformat(),
            "priority": priorities[i % len(priorities)],
            "confidence": 0.75 + (i * 0.01),
            "status": "processed"
        }
        emails.append(email)
    
    return emails

def generate_sample_analytics():
    """Generate sample analytics data"""
    return {
        "total_emails": 50,
        "categories": {
            "CUSTOMER_INQUIRY": 20,
            "SALES_OPPORTUNITY": 15,
            "SUPPORT_REQUEST": 10,
            "FEEDBACK": 5
        },
        "avg_confidence": 0.85,
        "avg_processing_time": 150,
        "time_series": [
            {
                "date": (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d'),
                "emails_processed": 10 + (i * 2),
                "categories": {
                    "CUSTOMER_INQUIRY": 5 + i,
                    "SALES_OPPORTUNITY": 3 + i,
                    "SUPPORT_REQUEST": 2 + i
                }
            } for i in range(7)
        ]
    }

def create_offline_qr_codes():
    """Create QR codes for offline access"""
    print("📱 Creating offline QR codes...")
    
    # Generate QR codes for localhost access
    try:
        import qrcode
        
        # Localhost QR code
        qr = qrcode.QRCode(version=1, box_size=12, border=4)
        qr.add_data("http://localhost:5000")
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        img.save("offline_dashboard_qr.png")
        
        print("✅ Offline QR code created: offline_dashboard_qr.png")
        print("📱 This QR code works without internet")
        
    except ImportError:
        print("❌ QR code library not installed")
        print("Run: python setup_qr_codes.py")

def main():
    """Main function"""
    print("🔌 Offline Dashboard Setup")
    print("=" * 30)
    print()
    
    # Create offline data
    offline_dir = create_offline_dashboard()
    
    # Create QR codes
    create_offline_qr_codes()
    
    print("\n📋 Offline Mode Instructions:")
    print("1. Start dashboard: python start_dashboard.py")
    print("2. Display offline QR code")
    print("3. Audience scans QR code")
    print("4. They access dashboard (no internet needed)")
    print()
    
    print("💡 Advantages:")
    print("✅ No internet required")
    print("✅ No WiFi issues")
    print("✅ Reliable connection")
    print("✅ Works anywhere")
    print()
    
    print("⚠️ Limitations:")
    print("• Only works on same machine")
    print("• Sample data only")
    print("• No real-time updates")

if __name__ == "__main__":
    main()
