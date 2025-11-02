#!/usr/bin/env python3
"""
Quick gcloud Installation Check
Checks if gcloud is properly installed for Windows
"""

import os
from pathlib import Path

def check_gcloud_installation():
    """Check gcloud installation status"""
    print("=" * 80)
    print("Google Cloud SDK Installation Check")
    print("=" * 80)
    print()
    
    # Check common locations
    base_paths = [
        Path(os.path.expanduser(r"~\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin")),
        Path(r"C:\Program Files (x86)\Google\Cloud SDK\google-cloud-sdk\bin"),
        Path(r"C:\Program Files\Google\Cloud SDK\google-cloud-sdk\bin"),
    ]
    
    found_installation = False
    
    for base_path in base_paths:
        if base_path.exists():
            found_installation = True
            print(f"✅ Found installation at: {base_path}")
            print()
            
            # Check for different file types
            cmd_file = base_path / 'gcloud.cmd'
            bat_file = base_path / 'gcloud.bat'
            unix_script = base_path / 'gcloud'
            
            print("  Checking for required files:")
            
            if cmd_file.exists():
                print(f"  ✅ gcloud.cmd found (Windows command file)")
                windows_ok = True
            else:
                print(f"  ❌ gcloud.cmd NOT FOUND")
                windows_ok = False
            
            if bat_file.exists():
                print(f"  ✅ gcloud.bat found (Windows batch file)")
            else:
                print(f"  ⚠️  gcloud.bat not found (optional)")
            
            if unix_script.exists():
                print(f"  ✅ gcloud script found (Unix script)")
            else:
                print(f"  ⚠️  gcloud script not found")
            
            print()
            
            if not windows_ok:
                print("=" * 80)
                print("⚠️  INSTALLATION INCOMPLETE")
                print("=" * 80)
                print()
                print("Your installation is missing gcloud.cmd (Windows executable).")
                print("This means the installation didn't complete properly.")
                print()
                print("SOLUTION: Reinstall Google Cloud SDK")
                print()
                print("Steps:")
                print("  1. Uninstall current installation:")
                print("     Settings → Apps → Google Cloud SDK → Uninstall")
                print()
                print("  2. Download Windows installer:")
                print("     https://cloud.google.com/sdk/docs/install")
                print()
                print("  3. Run installer and complete all steps")
                print("  4. Verify: gcloud --version")
                print()
                return False
            else:
                print("=" * 80)
                print("✅ INSTALLATION LOOKS GOOD")
                print("=" * 80)
                print()
                print("Next steps:")
                print("  1. Run: gcloud init (if not done)")
                print("  2. Run: gcloud auth application-default login")
                print("  3. Test: python test_bigquery_connection.py")
                print()
                return True
    
    if not found_installation:
        print("❌ No Google Cloud SDK installation found")
        print()
        print("Install from: https://cloud.google.com/sdk/docs/install")
        print()
        return False

if __name__ == "__main__":
    check_gcloud_installation()

