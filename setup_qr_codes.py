#!/usr/bin/env python3
"""
QR Code Installation and Test Script
Installs QR code dependencies and tests the functionality
"""

import subprocess
import sys
import os
from pathlib import Path

def install_qr_dependencies():
    """Install QR code dependencies"""
    print("🔧 Installing QR code dependencies...")
    
    try:
        # Install qrcode with PIL support
        subprocess.run([
            sys.executable, "-m", "pip", "install", "qrcode[pil]==7.4.2"
        ], check=True)
        print("✅ QR code dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install QR code dependencies: {e}")
        return False

def test_qr_generation():
    """Test QR code generation"""
    print("🧪 Testing QR code generation...")
    
    try:
        import qrcode
        from PIL import Image
        
        # Test basic QR code generation
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data("https://example.com")
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Save test image
        test_file = "test_qr.png"
        img.save(test_file)
        
        if Path(test_file).exists():
            print(f"✅ QR code test successful - saved to {test_file}")
            # Clean up test file
            os.remove(test_file)
            return True
        else:
            print("❌ QR code test failed - file not created")
            return False
            
    except ImportError as e:
        print(f"❌ QR code test failed - import error: {e}")
        return False
    except Exception as e:
        print(f"❌ QR code test failed: {e}")
        return False

def main():
    """Main function"""
    print("🎯 QR Code Setup for Email AI Dashboard")
    print("=" * 40)
    
    # Install dependencies
    if not install_qr_dependencies():
        return 1
    
    # Test functionality
    if not test_qr_generation():
        return 1
    
    print("\n✅ QR code setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Run: python generate_qr_codes.py")
    print("2. Start dashboard: python start_dashboard.py")
    print("3. Share QR codes with your audience")
    print("4. Audience scans QR codes to access dashboard")
    
    return 0

if __name__ == "__main__":
    exit(main())
