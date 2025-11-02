#!/usr/bin/env python3
"""
Mobile Dashboard Test Script
Tests the mobile-friendly dashboard functionality
"""

import os
import sys
import time
import webbrowser
from pathlib import Path
import subprocess
import threading

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import flask
        import flask_cors
        print("✅ Flask dependencies found")
        return True
    except ImportError as e:
        print(f"❌ Missing dependencies: {e}")
        print("Installing required packages...")
        
        # Install dashboard requirements
        requirements_file = Path(__file__).parent / "src" / "dashboard" / "requirements.txt"
        if requirements_file.exists():
            subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(requirements_file)])
            print("✅ Dependencies installed")
            return True
        else:
            print("❌ Requirements file not found")
            return False

def setup_environment():
    """Set up environment for dashboard"""
    # Create dashboard data directory
    dashboard_data_dir = Path("dashboard_data")
    dashboard_data_dir.mkdir(exist_ok=True)
    print(f"✅ Dashboard data directory: {dashboard_data_dir.absolute()}")
    
    # Set environment variables
    os.environ.setdefault('FLASK_ENV', 'development')
    os.environ.setdefault('FLASK_DEBUG', '1')
    
    return True

def start_mobile_dashboard():
    """Start the mobile-friendly dashboard"""
    print("📱 Starting Mobile-Friendly Email AI Dashboard...")
    print("=" * 60)
    
    # Check dependencies
    if not check_dependencies():
        print("❌ Failed to install dependencies")
        return False
    
    # Setup environment
    if not setup_environment():
        print("❌ Failed to setup environment")
        return False
    
    # Add src to path
    src_path = Path(__file__).parent / "src"
    sys.path.insert(0, str(src_path))
    
    # Change to dashboard directory for proper template resolution
    dashboard_dir = src_path / "dashboard"
    original_cwd = os.getcwd()
    os.chdir(dashboard_dir)
    
    try:
        # Import and run the dashboard app
        import importlib.util
        spec = importlib.util.spec_from_file_location("dashboard_app", "app.py")
        dashboard_app = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(dashboard_app)
        app = dashboard_app.app
        
        print("✅ Mobile dashboard application loaded")
        print("🌐 Dashboard will be available at: http://localhost:5000")
        print("📱 Mobile-friendly features:")
        print("   - Responsive layout for phones and tablets")
        print("   - Touch-friendly navigation")
        print("   - Mobile-optimized email cards")
        print("   - Hamburger menu for mobile navigation")
        print("   - Touch-friendly buttons and forms")
        print("   - Optimized charts for mobile viewing")
        print("\n📱 Mobile Testing Instructions:")
        print("   1. Open http://localhost:5000 on your phone")
        print("   2. Test the hamburger menu (top right)")
        print("   3. Scroll through the overview cards")
        print("   4. Check the mobile email cards")
        print("   5. Test search and filter functionality")
        print("   6. Verify charts are responsive")
        print("\nPress Ctrl+C to stop the dashboard")
        print("=" * 60)
        
        # Run the Flask app from the dashboard directory
        print(f"Running from directory: {os.getcwd()}")
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=True,
            threaded=True
        )
        
    except ImportError as e:
        print(f"❌ Failed to import dashboard app: {e}")
        print("Make sure you're running from the project root directory")
        os.chdir(original_cwd)
        return False
    except Exception as e:
        print(f"❌ Failed to start mobile dashboard: {e}")
        os.chdir(original_cwd)
        return False
    finally:
        # Restore original working directory
        os.chdir(original_cwd)

def main():
    """Main function"""
    print("📱 Mobile Dashboard Test")
    print("=" * 30)
    
    try:
        start_mobile_dashboard()
    except KeyboardInterrupt:
        print("\n\n👋 Mobile dashboard stopped by user")
        print("Thank you for testing the mobile dashboard!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
