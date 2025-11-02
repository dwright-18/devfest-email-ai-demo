#!/usr/bin/env python3
"""
Dashboard Startup Script
Starts the Email AI Dashboard web application
"""

import os
import sys
import subprocess
from pathlib import Path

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

def start_dashboard():
    """Start the dashboard application"""
    print("🚀 Starting Email AI Dashboard...")
    print("=" * 50)
    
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
    
    try:
        # Import and run the dashboard app
        import importlib.util
        spec = importlib.util.spec_from_file_location("dashboard_app", src_path / "dashboard" / "app.py")
        dashboard_app = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(dashboard_app)
        app = dashboard_app.app
        
        print("✅ Dashboard application loaded")
        print("🌐 Dashboard will be available at: http://localhost:5000")
        print("📊 Features available:")
        print("   - Real-time analytics")
        print("   - Email management")
        print("   - Tracking system monitoring")
        print("   - System health monitoring")
        print("   - Interactive charts")
        print("\nPress Ctrl+C to stop the dashboard")
        print("=" * 50)
        
        # Run the Flask app
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=True,
            threaded=True
        )
        
    except ImportError as e:
        print(f"❌ Failed to import dashboard app: {e}")
        print("Make sure you're running from the project root directory")
        return False
    except Exception as e:
        print(f"❌ Failed to start dashboard: {e}")
        return False

def main():
    """Main function"""
    print("🎯 Email AI Dashboard Startup")
    print("=" * 30)
    
    try:
        start_dashboard()
    except KeyboardInterrupt:
        print("\n\n👋 Dashboard stopped by user")
        print("Thank you for using Email AI Dashboard!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
