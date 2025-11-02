# Fix: BigQuery Service Test Failing (Other Tests Pass)

## Problem
- ✅ All other BigQuery tests pass (client, connection, permissions, query)
- ❌ Only "Our BigQuery Service" test fails

This means the direct BigQuery client works, but `BigQueryService` initialization is failing.

## Root Cause

The `BigQueryService` class has complex initialization logic that tries to:
1. Temporarily rename `credentials.json` to avoid conflicts
2. Use Application Default Credentials
3. Fallback to simple client creation

Since direct `bigquery.Client()` works, the issue is likely in the initialization flow.

## Quick Fixes (Try in Order)

### Fix 1: Use Environment Variable to Bypass credentials.json

Set an empty or dummy value to prevent credentials.json from being used:

**Windows PowerShell:**
```powershell
$env:GOOGLE_APPLICATION_CREDENTIALS=""
python test_bigquery_connection.py
```

**Windows Command Prompt:**
```cmd
set GOOGLE_APPLICATION_CREDENTIALS=
python test_bigquery_connection.py
```

**Linux/Mac:**
```bash
unset GOOGLE_APPLICATION_CREDENTIALS
python test_bigquery_connection.py
```

This tells the authentication library to skip `credentials.json` and use Application Default Credentials from `gcloud auth application-default login`.

### Fix 2: Rename credentials.json Temporarily

If you don't need Gmail OAuth right now:

```bash
# Rename it
mv credentials.json credentials.json.oauth

# Run test
python test_bigquery_connection.py

# Rename back if needed
mv credentials.json.oauth credentials.json
```

### Fix 3: Ensure gcloud ADC is Set Up

Since direct BigQuery client works, ADC should be working. But double-check:

```bash
# Verify ADC
gcloud auth application-default print-access-token

# If it fails, re-authenticate
gcloud auth application-default login
```

### Fix 4: Check for Backup File

If a previous test created `credentials.json.oauth.backup`, it might be interfering:

```bash
# Check if backup exists
ls credentials.json.oauth.backup

# If it exists, the rename logic might be confused
# Delete it and try again
rm credentials.json.oauth.backup
python test_bigquery_connection.py
```

## Understanding the Issue

The `BigQueryService.__init__()` method:
1. Tries to rename `credentials.json` if it's OAuth (not service account)
2. Uses `auth_default()` which might still pick up `credentials.json`
3. Falls back to `bigquery.Client(project=project_id)`

Since `bigquery.Client(project=project_id)` works in your direct tests, the fallback should work too. The issue is likely:
- The rename/restore logic is interfering
- An exception is being caught silently
- The fallback isn't being triggered

## Diagnostic Steps

1. **Run the improved test:**
   ```bash
   python test_bigquery_connection.py
   ```
   
   The new test shows:
   - Whether `credentials.json` exists and its type
   - Whether `BigQueryService.client` is None
   - Detailed error messages

2. **Check logs:**
   Look for messages like:
   - "Temporarily renamed credentials.json"
   - "Restored credentials.json"
   - "BigQuery service initialized"
   - Any error messages

3. **Compare with direct client:**
   If `test_bigquery_client()` passes but `test_our_bigquery_service()` fails, the issue is in `BigQueryService.__init__()`.

## Code Changes Made

1. **Improved test diagnostics** - Shows exactly what's happening during initialization
2. **Better error handling** - Won't fail silently if rename/restore fails
3. **Smarter rename logic** - Only renames if backup doesn't already exist

## Expected Result

After applying Fix 1 or 2, the test should pass:

```
✅ Our BigQuery service is available
✅ Our BigQuery service connection test passed
```

## If Still Failing

1. Check the diagnostic output from the improved test
2. Look at the exact error message
3. Verify `gcloud auth application-default login` was run
4. Try creating BigQueryService manually to see the error:

```python
from src.services.bigquery_service import BigQueryService
import logging
logging.basicConfig(level=logging.DEBUG)
service = BigQueryService(project_id='devfest-demo-473414')
print(f"Client: {service.client}")
```

This will show detailed logs about what's happening during initialization.

