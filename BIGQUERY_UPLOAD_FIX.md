# BigQuery Data Upload Fix

## Problem
Data was not being uploaded to BigQuery when processing emails.

## Root Causes Identified

### 1. **Missing Project ID in EmailProcessor** ❌
The main issue was that `run_demo.py` was creating `EmailProcessor()` without passing a `project_id`:

```python
# BEFORE (Line 107)
processor = EmailProcessor()  # ❌ No project_id!
```

When `project_id` is `None`, the BigQuery service might not initialize correctly if the `GOOGLE_CLOUD_PROJECT` environment variable is not set.

### 2. **Insufficient Logging** ⚠️
The BigQuery service had minimal logging, making it difficult to diagnose why insertions were failing.

### 3. **Silent Failures** ⚠️
Errors during BigQuery initialization or insertion were being caught but not providing enough diagnostic information.

## Fixes Applied

### ✅ Fix 1: Updated `run_demo.py`
Now passes `project_id` when creating `EmailProcessor`:

```python
# AFTER (Lines 107-109)
project_id = os.getenv('GOOGLE_CLOUD_PROJECT', 'devfest-demo-473414')
processor = EmailProcessor(project_id=project_id)  # ✅ Now passes project_id!
```

### ✅ Fix 2: Enhanced Logging in `bigquery_service.py`
Added detailed logging to track:
- When data insertion starts
- Which table is being used
- Success/failure with specific error details
- Tracking number and category for each email

```python
logger.info(f"Inserting data into BigQuery table: {table_id}")
logger.info(f"✅ Successfully logged email processing data to BigQuery: {tracking_number}")
logger.error(f"❌ Failed to log email processing data: {error}")
```

### ✅ Fix 3: Created Diagnostic Script
Created `fix_bigquery_upload.py` to diagnose and fix BigQuery upload issues:

- Checks project ID configuration
- Verifies BigQuery service initialization
- Tests table creation
- Tests data insertion
- Verifies analytics engine configuration
- Checks email processor setup
- Verifies existing data in BigQuery
- Automatically fixes `run_demo.py` if needed

## How to Use

### Step 1: Run the Diagnostic
```bash
python fix_bigquery_upload.py
```

This will:
- Check all components
- Identify issues
- Provide specific fixes
- Test data insertion
- Verify configuration

### Step 2: Ensure Authentication
Make sure you're authenticated with Google Cloud:

```bash
gcloud auth application-default login
```

Set your project ID:
```bash
export GOOGLE_CLOUD_PROJECT=devfest-demo-473414
```

On Windows PowerShell:
```powershell
$env:GOOGLE_CLOUD_PROJECT="devfest-demo-473414"
```

### Step 3: Process Emails
Now process some emails:

```bash
python run_demo.py
```

The script will now:
1. Initialize EmailProcessor with the correct project_id
2. Set up BigQuery connection
3. Log all emails to BigQuery
4. Provide detailed logging of the process

### Step 4: Verify Data in BigQuery
Wait 5-10 seconds after processing (BigQuery streaming inserts have a small delay), then check:

1. **Via Script:**
   ```bash
   python fix_bigquery_upload.py
   ```
   (Step 7 will verify data exists)

2. **Via BigQuery Console:**
   https://console.cloud.google.com/bigquery
   
   Query:
   ```sql
   SELECT COUNT(*) as total
   FROM `devfest-demo-473414.email_analytics.email_processing`
   ```

## Verification Checklist

- [ ] `GOOGLE_CLOUD_PROJECT` environment variable is set OR using default
- [ ] `gcloud auth application-default login` completed
- [ ] `run_demo.py` updated (or using fixed version)
- [ ] BigQuery service initializes successfully
- [ ] Tables exist in BigQuery (`email_processing`, etc.)
- [ ] Test insertion works (via diagnostic script)
- [ ] Emails are processed with `EmailProcessor(project_id=...)`
- [ ] Logs show "✅ Successfully logged email processing data to BigQuery"
- [ ] Data appears in BigQuery console (after 5-10 second delay)

## Common Issues and Solutions

### Issue: "BigQuery not available - skipping data logging"
**Solution:**
1. Run: `gcloud auth application-default login`
2. Set: `export GOOGLE_CLOUD_PROJECT=devfest-demo-473414`
3. Verify: `python test_bigquery_connection.py`

### Issue: "Cannot insert data into BigQuery"
**Possible causes:**
1. **Tables don't exist:** Run table creation
   ```python
   from src.services.bigquery_service import BigQueryService
   service = BigQueryService(project_id="devfest-demo-473414")
   service.create_dataset_and_tables()
   ```

2. **Permission issues:** Grant BigQuery Data Editor role
   ```bash
   gcloud projects add-iam-policy-binding devfest-demo-473414 \
     --member="user:YOUR_EMAIL@example.com" \
     --role="roles/bigquery.dataEditor"
   ```

3. **Schema mismatch:** Check error logs for specific field issues

### Issue: "No data found after processing"
**Solutions:**
1. Wait 5-10 seconds (BigQuery streaming insert delay)
2. Check logs for "✅ Successfully logged" messages
3. Verify EmailProcessor was created with project_id
4. Run diagnostic script to verify configuration

## Testing

Test the fix:

```bash
# 1. Run diagnostic
python fix_bigquery_upload.py

# 2. Process test emails
python run_demo.py

# 3. Verify data (wait 10 seconds)
python fix_bigquery_upload.py  # Step 7 will show data count
```

## Files Modified

1. **`run_demo.py`** - Fixed to pass project_id to EmailProcessor
2. **`src/services/bigquery_service.py`** - Enhanced logging for better diagnostics
3. **`fix_bigquery_upload.py`** - New diagnostic and fix script

## Next Steps

1. Run the diagnostic script to identify any remaining issues
2. Process some emails and check logs for successful BigQuery uploads
3. Verify data appears in BigQuery console
4. Check dashboard for analytics (should now pull from BigQuery)

## Support

If data still isn't uploading:
1. Check terminal output for specific error messages
2. Run `python fix_bigquery_upload.py` for detailed diagnostics
3. Verify BigQuery connection: `python test_bigquery_connection.py`
4. Check BigQuery console for any error messages

