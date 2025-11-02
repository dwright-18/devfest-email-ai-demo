#!/usr/bin/env python3
"""
QR Code Demo Script
Demonstrates how to use QR codes for audience access to the Email AI Dashboard
"""

import os
import sys
import time
import webbrowser
from pathlib import Path

def show_qr_codes():
    """Display QR codes and instructions"""
    print("🎯 Email AI Dashboard - QR Code Demo")
    print("=" * 50)
    print()
    
    # Check if QR codes exist
    qr_dir = Path("qr_codes")
    if not qr_dir.exists():
        print("❌ QR codes not found. Generating them now...")
        print("Run: python generate_qr_codes.py")
        return False
    
    # List available QR codes
    qr_files = list(qr_dir.glob("dashboard_*.png"))
    html_file = qr_dir / "qr_display.html"
    
    if not qr_files:
        print("❌ No QR code files found in qr_codes directory")
        return False
    
    print("📱 Available QR Codes:")
    print()
    
    for qr_file in qr_files:
        qr_type = qr_file.stem.split('_')[1]  # Extract type (local, public, localhost)
        print(f"   {qr_type.upper()}: {qr_file.name}")
    
    print()
    print("🌐 HTML Display:")
    if html_file.exists():
        print(f"   📄 {html_file.name}")
        print(f"   🔗 Open in browser: file://{html_file.absolute()}")
    else:
        print("   ❌ HTML display not found")
    
    print()
    print("📋 Usage Instructions:")
    print("1. Start your dashboard: python start_dashboard.py")
    print("2. Choose the appropriate QR code for your audience:")
    print("   - LOCAL: For audience on same WiFi/LAN")
    print("   - PUBLIC: For remote audience (requires port forwarding)")
    print("   - LOCALHOST: For testing on same machine")
    print("3. Display QR code on screen or share the image")
    print("4. Audience scans QR code with phone camera")
    print("5. They'll be taken directly to the dashboard")
    
    return True

def open_html_display():
    """Open the HTML QR code display"""
    html_file = Path("qr_codes/qr_display.html")
    
    if html_file.exists():
        print(f"\n🌐 Opening QR code display in browser...")
        webbrowser.open(f"file://{html_file.absolute()}")
        print("✅ HTML display opened in browser")
    else:
        print("❌ HTML display file not found")
        print("Run: python generate_qr_codes.py --html")

def demo_workflow():
    """Demonstrate the complete workflow"""
    print("\n🎬 Demo Workflow:")
    print("=" * 30)
    print()
    
    steps = [
        "1. Generate QR codes: python generate_qr_codes.py",
        "2. Start dashboard: python start_dashboard.py",
        "3. Open QR display: python demo_qr_codes.py --open",
        "4. Share QR code with audience",
        "5. Audience scans QR code",
        "6. They access dashboard on their devices"
    ]
    
    for step in steps:
        print(f"   {step}")
        time.sleep(0.5)
    
    print()
    print("✨ That's it! Your audience can now access the dashboard in real-time.")

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Demo QR codes for Email AI Dashboard")
    parser.add_argument("--open", action="store_true", help="Open HTML QR code display")
    parser.add_argument("--workflow", action="store_true", help="Show demo workflow")
    
    args = parser.parse_args()
    
    if args.workflow:
        demo_workflow()
        return 0
    
    # Show QR codes
    if not show_qr_codes():
        return 1
    
    # Open HTML display if requested
    if args.open:
        open_html_display()
    
    print()
    print("💡 Pro Tips:")
    print("   - Test QR codes before your presentation")
    print("   - Have backup URLs ready")
    print("   - Ensure audience is on the correct network")
    print("   - Use large, clear QR codes for better scanning")
    
    return 0

if __name__ == "__main__":
    exit(main())
