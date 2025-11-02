#!/usr/bin/env python3
"""
Setup gcloud CLI for BigQuery Authentication
Helps configure gcloud and set up Application Default Credentials
"""

import sys
import os
import subprocess
import shutil
from pathlib import Path

def find_gcloud():
    """Find gcloud installation"""
    print("🔍 Looking for gcloud CLI...")
    
    # Common locations - Windows uses .cmd or .bat files
    search_paths = [
        Path(r"C:\Program Files (x86)\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"),
        Path(r"C:\Program Files\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"),
        Path(os.path.expanduser(r"~\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd")),
        Path(os.path.expanduser(r"~\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.bat")),
    ]
    
    # Check if gcloud.cmd is in PATH (Windows preferred)
    gcloud_path = shutil.which('gcloud.cmd')
    if gcloud_path:
        print(f"✅ Found gcloud.cmd in PATH: {gcloud_path}")
        return gcloud_path
    
    # Check if gcloud is in PATH (might be Unix script)
    gcloud_path = shutil.which('gcloud')
    if gcloud_path:
        path_obj = Path(gcloud_path)
        print(f"ℹ️  Found gcloud in PATH: {gcloud_path}")
        
        # On Windows, we need .cmd or .bat, not the Unix script
        if path_obj.suffix not in ['.cmd', '.bat'] and path_obj.name == 'gcloud':
            # Try to find the .cmd version in the same directory
            cmd_version = path_obj.parent / 'gcloud.cmd'
            if cmd_version.exists():
                print(f"✅ Found gcloud.cmd in same directory: {cmd_version}")
                return str(cmd_version)
            bat_version = path_obj.parent / 'gcloud.bat'
            if bat_version.exists():
                print(f"✅ Found gcloud.bat in same directory: {bat_version}")
                return str(bat_version)
            else:
                # Try to find gcloud.cmd in parent directories
                print("  Looking for gcloud.cmd in installation directory...")
                # The Unix gcloud script location suggests the .cmd might be nearby
                # Try common patterns
                possible_dirs = [
                    path_obj.parent,
                    path_obj.parent.parent / 'bin',
                    Path(os.path.expanduser(r"~\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin")),
                ]
                for dir_path in possible_dirs:
                    cmd_file = dir_path / 'gcloud.cmd'
                    if cmd_file.exists():
                        print(f"✅ Found gcloud.cmd at: {cmd_file}")
                        return str(cmd_file)
        else:
            print(f"✅ Found gcloud in PATH: {gcloud_path}")
            return gcloud_path
    
    # Check common installation locations
    print("  Checking common installation locations...")
    for path in search_paths:
        if path.exists():
            print(f"✅ Found gcloud at: {path}")
            return str(path)
    
    # Also check without .cmd extension in those directories
    base_paths = [
        Path(r"C:\Program Files (x86)\Google\Cloud SDK\google-cloud-sdk\bin"),
        Path(r"C:\Program Files\Google\Cloud SDK\google-cloud-sdk\bin"),
        Path(os.path.expanduser(r"~\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin")),
        # Also check the user's specific AppData path directly
        Path(r"C:\Users\dwrig\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin"),
    ]
    
    for base_path in base_paths:
        if base_path.exists():
            # Check for .cmd first (Windows preferred)
            cmd_file = base_path / 'gcloud.cmd'
            if cmd_file.exists():
                print(f"✅ Found gcloud.cmd at: {cmd_file}")
                return str(cmd_file)
            # Then check for .bat
            bat_file = base_path / 'gcloud.bat'
            if bat_file.exists():
                print(f"✅ Found gcloud.bat at: {bat_file}")
                return str(bat_file)
            # Check if directory exists but we didn't find .cmd or .bat
            # This means we should check if .cmd exists but wasn't found by path search
            if base_path.exists() and base_path.is_dir():
                # List files to see what's actually there
                files_in_dir = list(base_path.glob('gcloud*'))
                if files_in_dir:
                    # Prefer .cmd, then .bat, then the script
                    for file in files_in_dir:
                        if file.suffix == '.cmd':
                            print(f"✅ Found gcloud.cmd at: {file}")
                            return str(file)
                    for file in files_in_dir:
                        if file.suffix == '.bat':
                            print(f"✅ Found gcloud.bat at: {file}")
                            return str(file)
                    # As last resort, use the Unix script (will need Python)
                    unix_file = base_path / 'gcloud'
                    if unix_file.exists():
                        print(f"⚠️  Found gcloud script (Unix) at: {unix_file}")
                        print(f"   Will try to run through Python")
                        return str(unix_file)
    
    print("❌ gcloud not found in PATH or common locations")
    print("   If gcloud is installed, it may not be in PATH")
    print()
    print("💡 You can run gcloud manually using the full path:")
    print('   & "$env:LOCALAPPDATA\\Google\\Cloud SDK\\google-cloud-sdk\\bin\\gcloud.cmd"')
    return None

def check_gcloud_version(gcloud_path):
    """Check if gcloud is working"""
    print("\n🔍 Checking gcloud version...")
    print(f"   Using: {gcloud_path}")
    
    # If it's a Unix script on Windows, we need to run it through Python
    is_unix_script = (
        os.name == 'nt' and 
        not gcloud_path.endswith('.cmd') and 
        not gcloud_path.endswith('.bat') and
        Path(gcloud_path).exists() and
        Path(gcloud_path).suffix == ''
    )
    
    if is_unix_script:
        # Unix script on Windows - need to run through Python
        try:
            print("   Detected Unix script, running through Python...")
            result = subprocess.run(
                ['python', gcloud_path, '--version'],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                print("✅ gcloud is working! (via Python)")
                print(result.stdout.strip())
                return True, 'python'  # Return execution method
            else:
                print(f"❌ Python execution failed (exit code {result.returncode})")
                if result.stderr:
                    print(f"   Error: {result.stderr}")
        except Exception as e:
            print(f"❌ Error running through Python: {e}")
    
    # Try normal execution for .cmd/.bat files
    needs_shell = gcloud_path.endswith('.cmd') or gcloud_path.endswith('.bat')
    
    try:
        result = subprocess.run(
            [gcloud_path, '--version'],
            capture_output=True,
            text=True,
            timeout=10,
            shell=needs_shell
        )
        
        if result.returncode == 0:
            print("✅ gcloud is working!")
            print(result.stdout.strip())
            return True, 'direct'
        else:
            print(f"❌ gcloud error (exit code {result.returncode})")
            if result.stderr:
                print(f"   Error: {result.stderr}")
            if result.stdout:
                print(f"   Output: {result.stdout}")
    except Exception as e:
        print(f"❌ Error running gcloud: {e}")
    
    # Try cmd.exe wrapper as last resort
    if os.name == 'nt':
        try:
            print("   Trying with cmd.exe wrapper...")
            result = subprocess.run(
                ['cmd.exe', '/c', f'"{gcloud_path}"', '--version'],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                print("✅ gcloud is working! (with cmd.exe)")
                print(result.stdout.strip())
                return True, 'cmdexe'
        except Exception as e2:
            print(f"   Also failed with cmd.exe: {e2}")
    
    return False, None

def run_gcloud_command(gcloud_path, args, timeout=300):
    """Run a gcloud command with the appropriate method"""
    is_unix_script = (
        os.name == 'nt' and 
        not gcloud_path.endswith('.cmd') and 
        not gcloud_path.endswith('.bat') and
        Path(gcloud_path).suffix == ''
    )
    
    if is_unix_script:
        # Unix script on Windows - run through Python
        cmd = ['python', gcloud_path] + args
    elif gcloud_path.endswith('.cmd') or gcloud_path.endswith('.bat'):
        # Windows batch file - use shell=True
        cmd = [gcloud_path] + args
        return subprocess.run(cmd, timeout=timeout, shell=True)
    else:
        # Normal executable
        cmd = [gcloud_path] + args
        return subprocess.run(cmd, timeout=timeout)
    
    return subprocess.run(cmd, timeout=timeout)

def setup_gcloud_initialization(gcloud_path):
    """Guide through gcloud initialization"""
    print("\n" + "=" * 80)
    print("STEP 1: Initialize gcloud (if not done already)")
    print("=" * 80)
    print()
    print("Run this command:")
    print(f"  {gcloud_path} init")
    print()
    print("This will:")
    print("  1. Set your default project")
    print("  2. Configure your account")
    print("  3. Set up authentication")
    print()
    print("💡 If you've already initialized, you can skip this step.")
    print()
    response = input("Would you like to run 'gcloud init' now? (y/n): ")
    
    if response.lower() == 'y':
        try:
            print("\n🔧 Running gcloud init...")
            result = run_gcloud_command(gcloud_path, ['init'], timeout=300)
            
            if result.returncode == 0:
                print("✅ gcloud initialized successfully")
                return True
            else:
                print("⚠️  gcloud init completed with warnings")
                return True
        except Exception as e:
            print(f"❌ Error: {e}")
            print("   You can run it manually later")
            return False
    return True

def setup_application_default_credentials(gcloud_path):
    """Set up Application Default Credentials"""
    print("\n" + "=" * 80)
    print("STEP 2: Set up Application Default Credentials")
    print("=" * 80)
    print()
    print("This is the KEY STEP for BigQuery authentication!")
    print()
    print("Run this command:")
    print(f"  {gcloud_path} auth application-default login")
    print()
    print("This will:")
    print("  1. Open a browser for authentication")
    print("  2. Store credentials separately from credentials.json")
    print("  3. Allow BigQuery to authenticate")
    print()
    response = input("Would you like to run it now? (y/n): ")
    
    if response.lower() == 'y':
        try:
            print("\n🔧 Running gcloud auth application-default login...")
            print("   This will open a browser window...")
            result = run_gcloud_command(
                gcloud_path, 
                ['auth', 'application-default', 'login'],
                timeout=300  # 5 minutes for browser auth
            )
            
            if result.returncode == 0:
                print("\n✅ Application Default Credentials set up successfully!")
                return True
            else:
                print("\n⚠️  Authentication may have failed")
                print("   Try running it manually in your terminal")
                return False
        except Exception as e:
            print(f"\n❌ Error: {e}")
            print("   You can run it manually:")
            is_unix = os.name == 'nt' and not gcloud_path.endswith('.cmd') and not gcloud_path.endswith('.bat')
            if is_unix:
                print(f'   python "{gcloud_path}" auth application-default login')
            else:
                print(f'   "{gcloud_path}" auth application-default login')
            return False
    else:
        print("\n💡 Run this command when ready:")
        print(f"   {gcloud_path} auth application-default login")
        return False

def verify_setup(gcloud_path):
    """Verify the setup"""
    print("\n" + "=" * 80)
    print("STEP 3: Verify Setup")
    print("=" * 80)
    print()
    
    # Check ADC
    print("Checking Application Default Credentials...")
    try:
        is_unix_script = (
            os.name == 'nt' and 
            not gcloud_path.endswith('.cmd') and 
            not gcloud_path.endswith('.bat') and
            Path(gcloud_path).suffix == ''
        )
        
        if is_unix_script:
            result = subprocess.run(
                ['python', gcloud_path, 'auth', 'application-default', 'print-access-token'],
                capture_output=True,
                text=True,
                timeout=10
            )
        elif gcloud_path.endswith('.cmd') or gcloud_path.endswith('.bat'):
            result = subprocess.run(
                [gcloud_path, 'auth', 'application-default', 'print-access-token'],
                capture_output=True,
                text=True,
                timeout=10,
                shell=True
            )
        else:
            result = subprocess.run(
                [gcloud_path, 'auth', 'application-default', 'print-access-token'],
                capture_output=True,
                text=True,
                timeout=10
            )
        
        if result.returncode == 0 and result.stdout.strip():
            print("✅ Application Default Credentials are working!")
            return True
        else:
            print("❌ Application Default Credentials not set up yet")
            print("   Run: gcloud auth application-default login")
            return False
    except Exception as e:
        print(f"❌ Error checking credentials: {e}")
        return False

def add_to_path_instructions(gcloud_path):
    """Provide instructions for adding gcloud to PATH"""
    print("\n" + "=" * 80)
    print("PATH Configuration (Optional)")
    print("=" * 80)
    print()
    print("If gcloud is not in your PATH, add it for easier access:")
    print()
    
    gcloud_dir = Path(gcloud_path).parent
    
    print("Windows PowerShell (temporary - this session only):")
    print(f'  $env:Path += ";{gcloud_dir}"')
    print()
    print("Windows - Add to System PATH permanently:")
    print("  1. Search 'Environment Variables' in Windows")
    print("  2. Edit 'Path' variable")
    print("  3. Add: " + str(gcloud_dir))
    print()
    print("After adding to PATH, you can use 'gcloud' directly")

def download_instructions():
    """Show download instructions if gcloud not found"""
    print("\n" + "=" * 80)
    print("Download and Install Google Cloud SDK")
    print("=" * 80)
    print()
    print("1. Go to: https://cloud.google.com/sdk/docs/install")
    print()
    print("2. Download the Windows installer")
    print()
    print("3. Run the installer and follow the prompts")
    print()
    print("4. After installation, run this script again:")
    print("   python setup_gcloud_for_bigquery.py")
    print()
    print("💡 The installer will typically add gcloud to your PATH automatically")

def main():
    """Main setup function"""
    print("=" * 80)
    print("Google Cloud SDK Setup for BigQuery")
    print("=" * 80)
    print()
    
    # Find gcloud
    gcloud_path = find_gcloud()
    
    if not gcloud_path:
        print("\n❌ gcloud CLI not found")
        download_instructions()
        return
    
    # Check if it works
    version_success, exec_method = check_gcloud_version(gcloud_path)
    if not version_success:
        print("\n⚠️  gcloud found but not working properly")
        print("   Try reinstalling from: https://cloud.google.com/sdk/docs/install")
        print("   Or run commands manually using the full path")
        return
    
    # Setup steps
    print("\n" + "=" * 80)
    print("SETUP STEPS")
    print("=" * 80)
    
    # Step 1: Initialize
    setup_gcloud_initialization(gcloud_path)
    
    # Step 2: ADC
    adc_setup = setup_application_default_credentials(gcloud_path)
    
    # Step 3: Verify
    if adc_setup:
        verify_setup(gcloud_path)
    
    # PATH instructions
    if 'gcloud' not in gcloud_path.lower() or '\\bin\\' not in gcloud_path:
        add_to_path_instructions(gcloud_path)
    
    # Final instructions
    print("\n" + "=" * 80)
    print("NEXT STEPS")
    print("=" * 80)
    print()
    print("1. If you completed all steps, test BigQuery:")
    print("   python test_bigquery_connection.py")
    print()
    print("2. The 'Our BigQuery Service' test should now pass")
    print()
    print("3. If you need to add gcloud to PATH, see instructions above")
    print()
    print("✅ Setup complete! BigQuery authentication should now work.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

