# BigQuery Permissions Fix Guide

## Quick Diagnosis

Run the diagnostic script:
```bash
python fix_bigquery_permissions.py
```

This will check:
1. ✅ Authentication status
2. ✅ Credentials conflicts
3. ✅ BigQuery permissions

## Common Issues and Solutions

### Issue 1: Authentication Not Set Up

**Symptom:** Tests fail at "BigQuery Client" or "Our BigQuery Service" step

**Error Messages:**
- `Application Default Credentials not found`
- `BigQuery initialization failed`
- `The file credentials.json does not have a valid type`

**Solution:**
```bash
gcloud auth application-default login
```

This authenticates using your Google account and stores credentials for Google Cloud libraries.

### Issue 2: Missing BigQuery Permissions

**Symptom:** Tests fail at "BigQuery Permissions" step

**Error Messages:**
- `Permission denied`
- `bigquery.datasets.list DENIED`
- `bigquery.jobs.create DENIED`

**Solution: Grant Required Roles**

#### Option A: Using Google Cloud Console (Recommended)

1. Go to: https://console.cloud.google.com/iam-admin/iam?project=devfest-demo-473414
2. Find your user account (the one you used for `gcloud auth application-default login`)
3. Click "Edit" (pencil icon)
4. Click "Add Another Role"
5. Add these roles:
   - **BigQuery Job User** (required for queries)
   - **BigQuery Data Editor** (required for creating/updating datasets and tables)

#### Option B: Using gcloud Command

Replace `YOUR_EMAIL@example.com` with your actual email:

```bash
# Grant query permissions
gcloud projects add-iam-policy-binding devfest-demo-473414 \
    --member='user:YOUR_EMAIL@example.com' \
    --role='roles/bigquery.jobUser'

# Grant data editor permissions (for creating tables)
gcloud projects add-iam-policy-binding devfest-demo-473414 \
    --member='user:YOUR_EMAIL@example.com' \
    --role='roles/bigquery.dataEditor'
```

### Issue 3: credentials.json Conflict

**Symptom:** Tests work partially but service initialization fails

**Error Messages:**
- `The file credentials.json does not have a valid type`
- `Type is None, expected one of ('service_account', ...)`

**Cause:** Your `credentials.json` is for Gmail OAuth, not BigQuery

**Solutions:**

#### Option A: Set GOOGLE_APPLICATION_CREDENTIALS (Recommended)

If you have a service account JSON file:

```bash
# Windows PowerShell
$env:GOOGLE_APPLICATION_CREDENTIALS="C:\path\to\service-account.json"

# Windows Command Prompt
set GOOGLE_APPLICATION_CREDENTIALS=C:\path\to\service-account.json

# Linux/Mac
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
```

#### Option B: Use Application Default Credentials

Just use `gcloud auth application-default login` (Solution 1) - this bypasses credentials.json entirely.

#### Option C: Rename OAuth Credentials

```bash
mv credentials.json gmail-oauth-credentials.json
```

Then update your Gmail service to use the new filename.

### Issue 4: Service Account Setup (For Production)

If you need to use a service account instead of your user account:

1. **Create Service Account:**
   - Go to: https://console.cloud.google.com/iam-admin/serviceaccounts?project=devfest-demo-473414
   - Click "Create Service Account"
   - Name it: `bigquery-service-account`
   - Click "Create and Continue"

2. **Grant Roles:**
   - Add role: **BigQuery Data Editor**
   - Add role: **BigQuery Job User**
   - Click "Continue" then "Done"

3. **Create Key:**
   - Click on the service account
   - Go to "Keys" tab
   - Click "Add Key" → "Create new key"
   - Choose JSON format
   - Download the file (save it securely, not in your project root)

4. **Set Environment Variable:**
   ```bash
   # Windows PowerShell
   $env:GOOGLE_APPLICATION_CREDENTIALS="C:\path\to\service-account-key.json"
   
   # Linux/Mac
   export GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account-key.json
   ```

## Step-by-Step Fix

1. **Run diagnostics:**
   ```bash
   python fix_bigquery_permissions.py
   ```

2. **Set up authentication:**
   ```bash
   gcloud auth application-default login
   ```

3. **Grant permissions:**
   - Go to Google Cloud Console IAM page
   - Add BigQuery roles to your account (see Issue 2 above)

4. **Test again:**
   ```bash
   python test_bigquery_connection.py
   ```

5. **If still failing, check:**
   ```bash
   python fix_bigquery_permissions.py
   ```

## Required Roles Summary

| Role | Purpose | Required For |
|------|---------|--------------|
| `roles/bigquery.jobUser` | Execute queries | ✅ All queries |
| `roles/bigquery.dataEditor` | Create/update tables | ✅ Table creation, data insertion |
| `roles/bigquery.dataViewer` | View data (optional) | Viewing existing data |

**Minimum required:** `bigquery.jobUser` + `bigquery.dataEditor`

## Verification

After fixing, run:

```bash
# Full test
python test_bigquery_connection.py

# Quick diagnostic
python fix_bigquery_permissions.py
```

All tests should pass:
- ✅ BigQuery Imports
- ✅ BigQuery Client
- ✅ BigQuery Connection
- ✅ BigQuery Permissions
- ✅ BigQuery Query
- ✅ Our BigQuery Service
- ✅ Analytics Engine

## Troubleshooting

### "Permission denied" but roles are granted
- Wait a few minutes for IAM changes to propagate
- Try logging out and back in: `gcloud auth application-default login`

### "Project not found"
- Verify project ID: `gcloud config get-value project`
- Set explicitly: `export GOOGLE_CLOUD_PROJECT=devfest-demo-473414`

### "Authentication failed"
- Check: `gcloud auth list`
- Re-authenticate: `gcloud auth application-default login`

### Still having issues?
1. Run `python fix_bigquery_permissions.py` for detailed diagnostics
2. Check the error messages in the test output
3. Verify your Google Cloud account has access to the project
4. Ensure you're using the correct project ID

