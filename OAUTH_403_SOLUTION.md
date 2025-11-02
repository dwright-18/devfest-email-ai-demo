# OAuth 403 Error - Complete Solution Guide

## The Problem
You're getting a 403 Forbidden error during Gmail OAuth authentication. This means Google is blocking your app from accessing Gmail.

## Root Cause
The 403 error occurs because your Google Cloud project is missing required OAuth configuration.

## Step-by-Step Solution

### STEP 1: Configure OAuth Consent Screen
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Select your project: `devfest-demo-473414`
3. Navigate to: **APIs & Services** → **OAuth consent screen**
4. Choose **"External"** user type
5. Fill in the required fields:
   - **App name**: Email AI Platform
   - **User support email**: devfest.email.demo@gmail.com
   - **Developer contact**: devfest.email.demo@gmail.com
6. Click **"Save and Continue"**
7. Skip scopes for now, click **"Save and Continue"**
8. In **Test users** section, click **"Add Users"**
9. Add: `devfest.email.demo@gmail.com`
10. Click **"Save and Continue"**

### STEP 2: Enable Gmail API
1. Go to: **APIs & Services** → **Library**
2. Search for: **"Gmail API"**
3. Click on **"Gmail API"**
4. Click **"Enable"**

### STEP 3: Verify App Status
1. Go back to **OAuth consent screen**
2. Ensure **Publishing status** is set to **"Testing"** (not "In production")
3. Verify that `devfest.email.demo@gmail.com` is listed in **Test users**

### STEP 4: Test Authentication
1. Wait 5-10 minutes for changes to propagate
2. Run: `python test_gmail_auth.py`
3. If still getting 403, delete `token.json` and try again

## Quick Checklist
- [ ] OAuth consent screen configured
- [ ] Gmail API enabled
- [ ] Test user added (devfest.email.demo@gmail.com)
- [ ] App in "Testing" mode
- [ ] Waited 5-10 minutes after changes

## Common Issues

### Issue 1: "App not verified"
**Solution**: Keep app in "Testing" mode and add your email as test user

### Issue 2: "Access blocked"
**Solution**: Ensure Gmail API is enabled and OAuth consent screen is configured

### Issue 3: "Invalid client"
**Solution**: Re-download credentials.json from Google Cloud Console

## After Fixing
Once you complete these steps:
1. Run: `python test_gmail_auth.py`
2. You should see: `[SUCCESS] Gmail authentication successful!`
3. Then run: `python test_gmail_demo.py`

## Still Having Issues?
If you're still getting 403 after following all steps:
1. Delete `token.json` file
2. Wait 10 minutes
3. Try authentication again
4. Check Google Cloud Console for any error messages
