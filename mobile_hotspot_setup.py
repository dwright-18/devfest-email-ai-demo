#!/usr/bin/env python3
"""
Mobile Hotspot Setup Guide for Email AI Dashboard
Handles unreliable venue WiFi by using mobile hotspot
"""

import subprocess
import sys
import time
from pathlib import Path

def setup_mobile_hotspot():
    """Guide for setting up mobile hotspot"""
    print("📱 Mobile Hotspot Setup for Email AI Dashboard")
    print("=" * 50)
    print()
    
    print("🔧 Setup Steps:")
    print("1. Enable mobile hotspot on your phone")
    print("2. Connect your laptop to the hotspot")
    print("3. Generate QR codes for hotspot network")
    print("4. Share hotspot details with audience")
    print()
    
    print("📋 Instructions for Audience:")
    print("1. Connect to your mobile hotspot WiFi")
    print("2. Scan QR code to access dashboard")
    print("3. Enjoy stable, fast connection!")
    print()
    
    print("💡 Advantages:")
    print("✅ Reliable connection (your control)")
    print("✅ Fast speeds (4G/5G)")
    print("✅ No venue WiFi issues")
    print("✅ Secure network")
    print()
    
    print("⚠️ Considerations:")
    print("• Data usage (monitor your plan)")
    print("• Battery drain on phone")
    print("• Limited concurrent connections")
    print("• May need to share hotspot password")

def generate_hotspot_qr_codes():
    """Generate QR codes for mobile hotspot setup"""
    print("🎯 Generating QR codes for mobile hotspot...")
    
    # Get current IP (will be hotspot IP when connected)
    try:
        import socket
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            hotspot_ip = s.getsockname()[0]
    except:
        hotspot_ip = "192.168.43.1"  # Common hotspot IP
    
    hotspot_url = f"http://{hotspot_ip}:5000"
    
    print(f"📡 Hotspot IP detected: {hotspot_ip}")
    print(f"🌐 Dashboard URL: {hotspot_url}")
    print()
    
    # Generate QR code for hotspot
    try:
        import qrcode
        qr = qrcode.QRCode(version=1, box_size=10, border=4)
        qr.add_data(hotspot_url)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        img.save("hotspot_dashboard_qr.png")
        
        print("✅ QR code generated: hotspot_dashboard_qr.png")
        print("📱 Display this QR code for audience to scan")
        
    except ImportError:
        print("❌ QR code library not installed")
        print("Run: python setup_qr_codes.py")

def main():
    """Main function"""
    setup_mobile_hotspot()
    generate_hotspot_qr_codes()
    
    print("\n🎬 Presentation Workflow:")
    print("1. Enable mobile hotspot")
    print("2. Connect laptop to hotspot")
    print("3. Start dashboard: python start_dashboard.py")
    print("4. Display QR code for audience")
    print("5. Audience connects to hotspot + scans QR")
    print("6. Everyone accesses dashboard reliably!")

if __name__ == "__main__":
    main()
