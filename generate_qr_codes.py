#!/usr/bin/env python3
"""
QR Code Generator for Email AI Dashboard
Generates QR codes that allow audience members to access the dashboard in real-time
"""

import os
import sys
import socket
import qrcode
import requests
from pathlib import Path
from datetime import datetime
import argparse
from typing import Optional, List

def get_local_ip() -> str:
    """Get the local IP address of the machine"""
    try:
        # Connect to a remote server to determine local IP
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
        return local_ip
    except Exception:
        # Fallback to localhost
        return "127.0.0.1"

def get_public_ip() -> Optional[str]:
    """Get the public IP address using external service"""
    try:
        response = requests.get("https://api.ipify.org", timeout=5)
        if response.status_code == 200:
            return response.text.strip()
    except Exception:
        pass
    return None

def create_qr_code(data: str, filename: str, size: int = 10) -> str:
    """Create a QR code image file"""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=size,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    
    # Create image
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Save image
    img.save(filename)
    return filename

def generate_dashboard_qr_codes(port: int = 5000, output_dir: str = "qr_codes") -> List[dict]:
    """Generate QR codes for dashboard access"""
    
    # Create output directory
    Path(output_dir).mkdir(exist_ok=True)
    
    # Get IP addresses
    local_ip = get_local_ip()
    public_ip = get_public_ip()
    
    # Generate QR codes
    qr_codes = []
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Local network access
    local_url = f"http://{local_ip}:{port}"
    local_qr_file = f"{output_dir}/dashboard_local_{timestamp}.png"
    create_qr_code(local_url, local_qr_file)
    qr_codes.append({
        "type": "local",
        "url": local_url,
        "file": local_qr_file,
        "description": "Access from same network (WiFi/LAN)",
        "ip": local_ip
    })
    
    # Public access (if available)
    if public_ip:
        public_url = f"http://{public_ip}:{port}"
        public_qr_file = f"{output_dir}/dashboard_public_{timestamp}.png"
        create_qr_code(public_url, public_qr_file)
        qr_codes.append({
            "type": "public",
            "url": public_url,
            "file": public_qr_file,
            "description": "Access from internet (requires port forwarding)",
            "ip": public_ip
        })
    
    # Localhost access
    localhost_url = f"http://localhost:{port}"
    localhost_qr_file = f"{output_dir}/dashboard_localhost_{timestamp}.png"
    create_qr_code(localhost_url, localhost_qr_file)
    qr_codes.append({
        "type": "localhost",
        "url": localhost_url,
        "file": localhost_qr_file,
        "description": "Access from same machine",
        "ip": "localhost"
    })
    
    return qr_codes

def print_qr_info(qr_codes: List[dict]):
    """Print QR code information"""
    print("🎯 Email AI Dashboard QR Codes Generated")
    print("=" * 50)
    print(f"📅 Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    for qr in qr_codes:
        print(f"📱 {qr['type'].upper()} Access:")
        print(f"   URL: {qr['url']}")
        print(f"   QR Code: {qr['file']}")
        print(f"   Description: {qr['description']}")
        print(f"   IP: {qr['ip']}")
        print()
    
    print("📋 Instructions:")
    print("1. Start your dashboard: python start_dashboard.py")
    print("2. Share the appropriate QR code with your audience")
    print("3. Audience scans QR code with their phone camera")
    print("4. They'll be taken directly to the dashboard")
    print()
    print("🔧 Network Setup:")
    print("- For LOCAL access: Ensure audience is on same WiFi/LAN")
    print("- For PUBLIC access: Configure router port forwarding")
    print("- For LOCALHOST: Only works on the same machine")
    print()

def create_html_qr_display(qr_codes: List[dict], output_file: str = "qr_codes/qr_display.html"):
    """Create an HTML file to display QR codes"""
    
    html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Email AI Dashboard - QR Codes</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        .qr-container {{
            max-width: 300px;
            margin: 0 auto;
        }}
        .qr-image {{
            width: 100%;
            height: auto;
            border: 2px solid #e5e7eb;
            border-radius: 8px;
        }}
    </style>
</head>
<body class="bg-gray-100 min-h-screen">
    <div class="container mx-auto px-4 py-8">
        <div class="text-center mb-8">
            <h1 class="text-4xl font-bold text-gray-800 mb-4">Email AI Dashboard</h1>
            <p class="text-xl text-gray-600">Scan QR Code to Access Real-Time Dashboard</p>
            <p class="text-sm text-gray-500 mt-2">Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <div class="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-6xl mx-auto">
"""
    
    for qr in qr_codes:
        qr_filename = Path(qr['file']).name
        html_content += f"""
            <div class="bg-white rounded-lg shadow-lg p-6 text-center">
                <h3 class="text-xl font-semibold text-gray-800 mb-4">{qr['type'].title()} Access</h3>
                <div class="qr-container mb-4">
                    <img src="{qr_filename}" alt="QR Code for {qr['type']} access" class="qr-image">
                </div>
                <p class="text-sm text-gray-600 mb-2">{qr['description']}</p>
                <p class="text-xs text-gray-500 font-mono">{qr['url']}</p>
                <div class="mt-4">
                    <span class="inline-block bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded">IP: {qr['ip']}</span>
                </div>
            </div>
"""
    
    html_content += """
        </div>
        
        <div class="mt-12 bg-white rounded-lg shadow-lg p-6 max-w-4xl mx-auto">
            <h2 class="text-2xl font-bold text-gray-800 mb-4">Instructions</h2>
            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                    <h3 class="text-lg font-semibold text-gray-700 mb-2">For Audience:</h3>
                    <ol class="list-decimal list-inside space-y-2 text-gray-600">
                        <li>Open your phone's camera app</li>
                        <li>Point camera at the QR code</li>
                        <li>Tap the notification to open dashboard</li>
                        <li>View real-time email analytics</li>
                    </ol>
                </div>
                <div>
                    <h3 class="text-lg font-semibold text-gray-700 mb-2">For Presenter:</h3>
                    <ol class="list-decimal list-inside space-y-2 text-gray-600">
                        <li>Start dashboard: <code class="bg-gray-100 px-2 py-1 rounded">python start_dashboard.py</code></li>
                        <li>Display this page on screen</li>
                        <li>Share appropriate QR code</li>
                        <li>Monitor audience engagement</li>
                    </ol>
                </div>
            </div>
        </div>
        
        <div class="mt-8 text-center">
            <p class="text-sm text-gray-500">
                Email AI Dashboard QR Code Generator | Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            </p>
        </div>
    </div>
</body>
</html>
"""
    
    # Write HTML file
    Path(output_file).parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    return output_file

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Generate QR codes for Email AI Dashboard access")
    parser.add_argument("--port", "-p", type=int, default=5000, help="Dashboard port (default: 5000)")
    parser.add_argument("--output", "-o", default="qr_codes", help="Output directory (default: qr_codes)")
    parser.add_argument("--html", action="store_true", help="Generate HTML display page")
    parser.add_argument("--size", "-s", type=int, default=10, help="QR code size (default: 10)")
    
    args = parser.parse_args()
    
    print("🚀 Generating QR codes for Email AI Dashboard...")
    
    try:
        # Generate QR codes
        qr_codes = generate_dashboard_qr_codes(args.port, args.output)
        
        # Print information
        print_qr_info(qr_codes)
        
        # Generate HTML display if requested
        if args.html:
            html_file = create_html_qr_display(qr_codes, f"{args.output}/qr_display.html")
            print(f"📄 HTML display created: {html_file}")
            print(f"🌐 Open in browser: file://{Path(html_file).absolute()}")
        
        print("✅ QR codes generated successfully!")
        print(f"📁 Files saved to: {Path(args.output).absolute()}")
        
    except Exception as e:
        print(f"❌ Error generating QR codes: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
