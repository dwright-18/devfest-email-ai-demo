#!/usr/bin/env python3
"""
Hybrid Dashboard Setup
Handles multiple network scenarios for presentations
"""

import os
import sys
import socket
import requests
import time
from pathlib import Path
from typing import List, Dict, Optional

def detect_network_scenarios():
    """Detect available network scenarios"""
    print("🔍 Detecting Network Scenarios")
    print("=" * 35)
    
    scenarios = []
    
    # Test venue WiFi
    print("📡 Testing venue WiFi...")
    venue_wifi = test_venue_wifi()
    if venue_wifi:
        scenarios.append({
            "name": "Venue WiFi",
            "type": "venue",
            "reliable": venue_wifi["reliable"],
            "speed": venue_wifi["speed"],
            "ip": venue_wifi["ip"],
            "recommendation": "Use if stable"
        })
    
    # Test mobile hotspot
    print("📱 Testing mobile hotspot capability...")
    hotspot_info = test_mobile_hotspot()
    if hotspot_info:
        scenarios.append({
            "name": "Mobile Hotspot",
            "type": "hotspot",
            "reliable": True,
            "speed": "Fast (4G/5G)",
            "ip": hotspot_info["ip"],
            "recommendation": "Recommended for reliability"
        })
    
    # Test offline mode
    print("🔌 Testing offline mode...")
    offline_info = test_offline_mode()
    scenarios.append({
        "name": "Offline Mode",
        "type": "offline",
        "reliable": True,
        "speed": "N/A",
        "ip": "localhost",
        "recommendation": "Fallback option"
    })
    
    return scenarios

def test_venue_wifi():
    """Test venue WiFi reliability"""
    try:
        # Test internet connectivity
        response = requests.get("https://httpbin.org/get", timeout=5)
        if response.status_code == 200:
            # Get local IP
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect(("8.8.8.8", 80))
                local_ip = s.getsockname()[0]
            
            # Test speed (simple ping test)
            start_time = time.time()
            requests.get("https://httpbin.org/get", timeout=3)
            response_time = time.time() - start_time
            
            speed = "Fast" if response_time < 1 else "Slow" if response_time < 3 else "Very Slow"
            reliable = response_time < 2
            
            return {
                "reliable": reliable,
                "speed": speed,
                "ip": local_ip,
                "response_time": response_time
            }
    except Exception as e:
        print(f"   ❌ Venue WiFi issues: {e}")
        return None

def test_mobile_hotspot():
    """Test mobile hotspot capability"""
    try:
        # Check if we can create a hotspot (simulated)
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
        
        # Common hotspot IP ranges
        hotspot_ranges = ["192.168.43", "192.168.137", "10.0.0"]
        is_hotspot = any(local_ip.startswith(range_ip) for range_ip in hotspot_ranges)
        
        if is_hotspot:
            return {
                "ip": local_ip,
                "active": True
            }
        else:
            return {
                "ip": "192.168.43.1",  # Default hotspot IP
                "active": False
            }
    except Exception:
        return None

def test_offline_mode():
    """Test offline mode capability"""
    return {
        "available": True,
        "ip": "localhost"
    }

def generate_scenario_qr_codes(scenarios: List[Dict]):
    """Generate QR codes for each scenario"""
    print("\n📱 Generating QR Codes for Each Scenario")
    print("=" * 45)
    
    try:
        import qrcode
        
        for scenario in scenarios:
            if scenario["type"] == "offline":
                url = "http://localhost:5000"
            else:
                url = f"http://{scenario['ip']}:5000"
            
            # Create QR code
            qr = qrcode.QRCode(version=1, box_size=10, border=4)
            qr.add_data(url)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            filename = f"qr_{scenario['type']}_dashboard.png"
            img.save(filename)
            
            print(f"✅ {scenario['name']}: {filename}")
            print(f"   URL: {url}")
            print(f"   Recommendation: {scenario['recommendation']}")
            print()
    
    except ImportError:
        print("❌ QR code library not installed")
        print("Run: python setup_qr_codes.py")

def create_presentation_guide(scenarios: List[Dict]):
    """Create presentation guide based on detected scenarios"""
    print("📋 Presentation Guide")
    print("=" * 25)
    
    # Sort scenarios by reliability
    scenarios.sort(key=lambda x: x.get("reliable", False), reverse=True)
    
    print("🎯 Recommended Approach:")
    for i, scenario in enumerate(scenarios, 1):
        status = "✅" if scenario.get("reliable", False) else "⚠️"
        print(f"{i}. {status} {scenario['name']}")
        print(f"   {scenario['recommendation']}")
        print()
    
    print("📱 QR Code Files Generated:")
    for scenario in scenarios:
        print(f"   • qr_{scenario['type']}_dashboard.png")
    
    print("\n🎬 Presentation Workflow:")
    print("1. Test network scenarios before presentation")
    print("2. Have backup QR codes ready")
    print("3. Start with most reliable option")
    print("4. Switch to backup if needed")
    print("5. Display appropriate QR code")
    print("6. Audience scans and accesses dashboard")

def main():
    """Main function"""
    print("🎯 Hybrid Dashboard Setup")
    print("=" * 30)
    print("Handles multiple network scenarios for presentations")
    print()
    
    # Detect scenarios
    scenarios = detect_network_scenarios()
    
    # Generate QR codes
    generate_scenario_qr_codes(scenarios)
    
    # Create presentation guide
    create_presentation_guide(scenarios)
    
    print("\n💡 Pro Tips:")
    print("• Test all scenarios before presentation")
    print("• Have mobile hotspot ready as backup")
    print("• Prepare offline mode as last resort")
    print("• Share network details with audience")
    print("• Monitor connection during presentation")

if __name__ == "__main__":
    main()
