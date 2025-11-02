# BigQuery Authentication Using gcloud CLI

## Problem

The `credentials.json` file (used for Gmail OAuth) conflicts with BigQuery authentication because the Google auth library checks `credentials.json` in the current directory **before** checking Application Default Credentials (ADC) from gcloud.

## Solution: Use gcloud CLI's Application Default Credentials

Instead of renaming `credentials.json` or using complex workarounds, we use **gcloud CLI's ADC** directly.

### How It Works

1. **gcloud CLI stores ADC separately:**
   - Windows: `%APPDATA%\gcloud\application_default_credentials.json`
   - Linux/Mac: `~/.config/gcloud/application_default_credentials.json`

2. **BigQueryService automatically finds and uses it:**
   - The code locates the ADC file using `google.auth._cloud_sdk`
   - Sets `GOOGLE_APPLICATION_CREDENTIALS` to point to the ADC file
   - This bypasses `credentials.json` completely

### Setup Steps

#### 1. Ensure gcloud CLI is Installed

```powershell
# Check if gcloud is installed
gcloud --version

# If not installed, download from:
# https://cloud.google.com/sdk/docs/install
```

#### 2. Set Up Application Default Credentials

```powershell
# Initialize gcloud (first time only)
gcloud init

# Set up Application Default Credentials (KEY STEP!)
gcloud auth application-default login

# This will:
# - Open a browser for authentication
# - Store credentials in %APPDATA%\gcloud\application_default_credentials.json
# - Separate from credentials.json (Gmail OAuth)
```

#### 3. Verify ADC is Set Up

```powershell
# Check if ADC file exists
Test-Path "$env:APPDATA\gcloud\application_default_credentials.json"

# Test ADC works
gcloud auth application-default print-access-token
```

#### 4. Test BigQuery

```powershell
# Run the test
python test_bigquery_connection.py

# All tests should pass, including "Our BigQuery Service"
```

## What Changed in the Code

The `BigQueryService.__init__()` now:

1. **Checks for existing `GOOGLE_APPLICATION_CREDENTIALS`** environment variable
2. **If not set, automatically locates gcloud's ADC file** using `_cloud_sdk.get_application_default_credentials_path()`
3. **Sets `GOOGLE_APPLICATION_CREDENTIALS`** to point to the ADC file
4. **Creates BigQuery client normally** - it will use the ADC file, bypassing `credentials.json`

## Benefits

✅ **No need to rename `credentials.json`** - Both Gmail OAuth and BigQuery work together  
✅ **Clean solution** - Uses standard Google Cloud authentication patterns  
✅ **Automatic** - Code finds ADC file automatically  
✅ **No manual file management** - gcloud handles everything  

## Troubleshooting

### If ADC file not found:

```
gcloud auth application-default login
```

### If authentication fails:

```powershell
# Verify ADC file exists
Get-Content "$env:APPDATA\gcloud\application_default_credentials.json"

# Re-authenticate
gcloud auth application-default login --no-browser
```

### If BigQuery still fails:

1. Check project ID is correct
2. Verify you have BigQuery permissions
3. Make sure ADC login completed successfully

## Alternative: Manual Setup

If you prefer to set it manually:

```powershell
# Set GOOGLE_APPLICATION_CREDENTIALS to ADC file
$env:GOOGLE_APPLICATION_CREDENTIALS = "$env:APPDATA\gcloud\application_default_credentials.json"

# Then run tests
python test_bigquery_connection.py
```

This achieves the same result - the code will detect it's already set and use it.

