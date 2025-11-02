# Gmail OAuth Credentials Setup Guide

## Step-by-Step Instructions

### Step 1: Google Cloud Console Setup

1. **Go to Google Cloud Console**
   - Visit: https://console.cloud.google.com/
   - Sign in with your Google account

2. **Create or Select Project**
   - Click on the project dropdown at the top
   - Either create a new project or select existing one
   - Note your Project ID (you'll need this)

3. **Enable Gmail API**
   - Go to "APIs & Services" → "Library"
   - Search for "Gmail API"
   - Click on "Gmail API" and press "Enable"

### Step 2: Create OAuth 2.0 Credentials

1. **Go to Credentials**
   - Navigate to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "OAuth 2.0 Client IDs"

2. **Configure OAuth Consent Screen** (if first time)
   - Click "Configure Consent Screen"
   - Choose "External" user type
   - Fill in required fields:
     - App name: "Email AI Platform"
     - User support email: your email
     - Developer contact: your email
   - Click "Save and Continue"
   - Skip scopes for now, click "Save and Continue"
   - Add test users (your email address)
   - Click "Save and Continue"

3. **Create OAuth 2.0 Client ID**
   - Application type: "Desktop application"
   - Name: "Email AI Gmail Client"
   - Click "Create"

4. **Download Credentials**
   - Click the download button (⬇️) next to your new client
   - Save the JSON file as `credentials.json`
   - Place it in your project root directory

### Step 3: Test Your Setup

Once you have `credentials.json` in your project root:

```bash
# Test Gmail authentication
python test_gmail_auth.py

# Test full Gmail service
python test_gmail_demo.py
```

## Expected File Structure

```
email_ai_demo/
├── credentials.json          # ← Your OAuth credentials (download from Google Cloud)
├── test_gmail_auth.py        # ← Authentication test script
├── src/services/gmail_service.py
└── config/settings.py
```

## Troubleshooting

### Common Issues:

1. **"Credentials file not found"**
   - Make sure `credentials.json` is in the project root
   - Check the file name is exactly `credentials.json`

2. **"Authentication failed"**
   - Verify your Google Cloud Project ID
   - Check that Gmail API is enabled
   - Ensure OAuth consent screen is configured

3. **"Access denied"**
   - Make sure you're using the correct Google account
   - Check that your email is added as a test user

4. **"Invalid client"**
   - Re-download credentials from Google Cloud Console
   - Make sure you selected "Desktop application"

### Testing Your Credentials:

```bash
# Basic test
python test_basic_gmail.py

# Authentication test
python test_gmail_auth.py

# Full demo
python test_gmail_demo.py
```

## Security Notes

- Keep `credentials.json` secure and don't commit to version control
- The file contains sensitive OAuth information
- Only share with trusted team members

## Next Steps

After successful authentication:
1. Test email fetching: `python test_gmail_demo.py`
2. Run full demo: `python run_demo.py`
3. Implement AI classifier and other components
