# BigQuery Credentials Fix

## Problem

BigQuery tables are blank because the BigQuery service isn't authenticating properly. The error was:

```
BigQuery initialization failed: The file credentials.json does not have a valid type. 
Type is None, expected one of ('authorized_user', 'service_account', ...)
```

## Root Cause

- `credentials.json` is an OAuth client credentials file (for Gmail API)
- BigQuery requires **service account credentials** or **Application Default Credentials**
- The code was trying to use `credentials.json` for BigQuery, which doesn't work

## Solution

The BigQuery service has been updated to use **Application Default Credentials**, which supports multiple authentication methods:

### Option 1: Application Default Login (Recommended for Development)

```bash
gcloud auth application-default login
```

This is the easiest method. It uses your user account for authentication.

### Option 2: Service Account JSON File (For Production)

1. **Create a service account** in Google Cloud Console:
   - Go to: https://console.cloud.google.com/iam-admin/serviceaccounts
   - Select your project: `devfest-demo-473414`
   - Click "Create Service Account"
   - Name it: `bigquery-service-account`
   - Grant roles:
     - `BigQuery Data Editor`
     - `BigQuery Job User`
   - Click "Done"

2. **Create and download key**:
   - Click on the service account
   - Go to "Keys" tab
   - Click "Add Key" → "Create new key"
   - Choose JSON format
   - Download the file

3. **Set environment variable**:
   ```bash
   # Windows (PowerShell)
   $env:GOOGLE_APPLICATION_CREDENTIALS="C:\path\to\service-account.json"
   
   # Windows (Command Prompt)
   set GOOGLE_APPLICATION_CREDENTIALS=C:\path\to\service-account.json
   
   # Linux/Mac
   export GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
   ```

4. **Save as file** (optional but recommended):
   - Save the service account JSON as `service-account.json` in your project root
   - Add to `.gitignore` (don't commit credentials!)
   - Set environment variable to point to it

## Verification

After setting up credentials, verify it works:

```bash
python diagnose_bigquery_insertion.py
```

You should see:
```
✅ BigQuery service is available
✅ Tables exist or were created successfully
✅ Test email inserted successfully
```

## Quick Fix (Development)

If you just want to test quickly:

```bash
# 1. Install gcloud CLI if not installed
# Download from: https://cloud.google.com/sdk/docs/install

# 2. Login
gcloud auth application-default login

# 3. Set project
gcloud config set project devfest-demo-473414

# 4. Test
python diagnose_bigquery_insertion.py
```

## After Fixing Credentials

1. **Restart the dashboard** (if running):
   ```bash
   # Press Ctrl+C to stop
   python start_dashboard.py
   ```

2. **Process some emails**:
   ```bash
   python run_demo.py
   ```

3. **Verify data in BigQuery**:
   - Check dashboard: http://localhost:5000
   - Or BigQuery console: https://console.cloud.google.com/bigquery
   - Query: `SELECT * FROM \`devfest-demo-473414.email_analytics.email_processing\``

## Important Notes

- **Don't mix credential types**: 
  - `credentials.json` = OAuth client (for Gmail)
  - `service-account.json` = Service account (for BigQuery)
  - These are different files for different purposes

- **Environment variable takes precedence**:
  - `GOOGLE_APPLICATION_CREDENTIALS` is checked first
  - Then application default credentials
  - Then gcloud config

- **For production**: Use service account JSON file
- **For development**: `gcloud auth application-default login` is easiest

## Troubleshooting

### "Application Default Credentials not found"

**Solution**: Run `gcloud auth application-default login`

### "Permission denied"

**Solution**: Ensure your account or service account has:
- `BigQuery Data Editor` role
- `BigQuery Job User` role

### "Project not found"

**Solution**: Verify project ID is correct:
```bash
gcloud config set project devfest-demo-473414
```

### Still not working?

1. Check BigQuery API is enabled:
   ```bash
   gcloud services enable bigquery.googleapis.com
   ```

2. Verify you can access BigQuery:
   ```bash
   bq ls
   ```

3. Check the diagnostic script output for specific errors

