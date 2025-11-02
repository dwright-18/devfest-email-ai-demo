# Google Cloud SDK Setup Guide for BigQuery

## Quick Start

Run the setup script:
```bash
python setup_gcloud_for_bigquery.py
```

This will guide you through the entire setup process.

## Manual Setup Steps

### Step 1: Download and Install

1. **Download Google Cloud SDK:**
   - Go to: https://cloud.google.com/sdk/docs/install
   - Download the Windows installer

2. **Run the installer:**
   - Follow the installation wizard
   - The installer will add gcloud to your PATH automatically

3. **Verify installation:**
   ```bash
   gcloud --version
   ```

### Step 2: Initialize gcloud

Run this command (only needed once):
```bash
gcloud init
```

This will:
- Set your default project (`devfest-demo-473414`)
- Configure your Google account
- Set up basic authentication

**Follow the prompts:**
1. Select your Google account
2. Choose project: `devfest-demo-473414`
3. Confirm default region

### Step 3: Set Up Application Default Credentials

**This is the critical step for BigQuery!**

```bash
gcloud auth application-default login
```

This will:
1. Open a browser window
2. Ask you to sign in with your Google account
3. Store credentials in a separate location from `credentials.json`
4. Allow BigQuery to authenticate automatically

**Complete the browser authentication** - when done, you'll see a success message.

### Step 4: Verify Setup

Test that it's working:
```bash
gcloud auth application-default print-access-token
```

You should see an access token (long string of characters).

### Step 5: Test BigQuery

Run the BigQuery connection test:
```bash
python test_bigquery_connection.py
```

All tests should now pass, including "Our BigQuery Service" test!

## Troubleshooting

### gcloud not found

If you get "gcloud is not recognized":

**Option A: Add to PATH manually**
1. Find gcloud installation (usually at):
   - `C:\Program Files (x86)\Google\Cloud SDK\google-cloud-sdk\bin`
   - Or `%LOCALAPPDATA%\Google\Cloud SDK\google-cloud-sdk\bin`

2. Add to PATH:
   - Search "Environment Variables" in Windows
   - Edit "Path" variable
   - Add the `bin` directory path

**Option B: Use full path**
Instead of `gcloud`, use the full path:
```bash
"C:\Program Files (x86)\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd" --version
```

### Authentication Errors

If `gcloud auth application-default login` fails:

1. **Check internet connection**
2. **Try again** - sometimes the browser auth times out
3. **Use no-browser mode:**
   ```bash
   gcloud auth application-default login --no-browser
   ```
   Then follow the instructions to get a verification code

### Permission Errors

After setting up authentication, you might still get permission errors. Grant yourself BigQuery roles:

1. Go to: https://console.cloud.google.com/iam-admin/iam?project=devfest-demo-473414
2. Find your account
3. Add roles:
   - **BigQuery Job User**
   - **BigQuery Data Editor**

## Why This Fixes the Problem

**Before:**
- `credentials.json` (Gmail OAuth) interferes with BigQuery authentication
- BigQuery service can't initialize properly
- Service test fails

**After:**
- Application Default Credentials stored separately
- BigQuery uses ADC instead of credentials.json
- Both Gmail OAuth and BigQuery can work together
- Service test passes

## Verification

After setup, you should see:

```
✅ BigQuery service initialized for project devfest-demo-473414
✅ Our BigQuery service connection test passed
```

Instead of:

```
❌ Application Default Credentials not found
❌ BigQuery initialization failed
```

## Next Steps

1. ✅ Complete gcloud setup
2. ✅ Run BigQuery tests to verify
3. ✅ Continue with email processing and analytics

## Need Help?

If you encounter issues:
1. Check the error messages carefully
2. Verify gcloud is in your PATH
3. Try running `gcloud auth application-default login` again
4. Check Google Cloud Console for permissions

