# Fix: gcloud Installation Issue

## Problem Identified

Your gcloud installation is **incomplete**:
- ✅ Found: Unix `gcloud` script
- ❌ Missing: `gcloud.cmd` (Windows batch file)
- ❌ The Unix script can't run on Windows

This suggests the installation didn't complete properly or was installed incorrectly.

## Solution: Reinstall Google Cloud SDK

### Step 1: Uninstall Current Installation

**Option A: Remove via Programs (Recommended)**
1. Open "Settings" → "Apps" → "Apps & features"
2. Search for "Google Cloud SDK"
3. Click "Uninstall"

**Option B: Manual Removal**
```powershell
# Remove the installation directory
Remove-Item -Recurse -Force "$env:LOCALAPPDATA\Google\Cloud SDK"
```

### Step 2: Download Windows Installer

1. **Go to:** https://cloud.google.com/sdk/docs/install
2. **Click:** "Download for Windows"
3. **Choose:** "Bundled Python" installer (recommended)
   - This includes Python, so you don't need to worry about running scripts

### Step 3: Install

1. Run the downloaded installer (`.exe` file)
2. Follow the installation wizard
3. **Important:** Make sure to check:
   - ✅ "Add Cloud SDK to PATH"
   - ✅ Complete all installation steps

### Step 4: Verify Installation

After installation, open a **NEW** PowerShell window and test:

```powershell
# Check version
gcloud --version

# Should show something like:
# Google Cloud SDK 450.0.0
# ...
```

### Step 5: Set Up Authentication

Once gcloud is properly installed:

```powershell
# Initialize gcloud (first time only)
gcloud init

# Set up Application Default Credentials (KEY STEP!)
gcloud auth application-default login
```

### Step 6: Test BigQuery

```bash
python test_bigquery_connection.py
```

## Quick Alternative: Use gcloud via Python Script

If you want to avoid reinstalling right now, you can create a simple wrapper:

```python
# save as gcloud_wrapper.py
import subprocess
import sys
import os

gcloud_path = r"C:\Users\dwrig\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.bat"

# If .cmd/.bat doesn't exist, we need to reinstall
if not os.path.exists(gcloud_path.replace('.bat', '.cmd')):
    print("ERROR: gcloud.cmd not found. Please reinstall Google Cloud SDK.")
    print("Download: https://cloud.google.com/sdk/docs/install")
    sys.exit(1)

subprocess.run([gcloud_path] + sys.argv[1:])
```

But **reinstalling is the better solution** for long-term use.

## Why Reinstall?

The current installation is missing Windows-specific files (`gcloud.cmd`). A proper Windows installation includes:
- `gcloud.cmd` - Windows command file
- `gcloud.bat` - Alternative Windows batch file  
- `gcloud` - Unix script (for cross-platform compatibility)
- Proper PATH integration
- Windows-specific wrappers

## After Reinstallation

1. ✅ `gcloud --version` works
2. ✅ `gcloud init` works
3. ✅ `gcloud auth application-default login` works
4. ✅ BigQuery authentication works
5. ✅ BigQuery service test passes

The reinstallation should take about 5-10 minutes and will solve the authentication issues permanently.

