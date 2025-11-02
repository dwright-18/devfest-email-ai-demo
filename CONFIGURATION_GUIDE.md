# Gmail Service Configuration Guide

## Where to Add Your Credentials and Settings

### 1. Environment Variables (.env file)

Create a `.env` file in the project root with your actual credentials:

```bash
# .env file (create this file in the project root)
GOOGLE_CLOUD_PROJECT=your-actual-project-id
VERTEX_AI_LOCATION=us-central1
BIGQUERY_DATASET=email_analytics
GMAIL_CREDENTIALS=credentials.json
SLACK_WEBHOOK_URL=
DEMO_EMAIL=devfest.email.demo@gmail.com
```

### 2. Gmail OAuth Credentials (credentials.json)

Download OAuth credentials from Google Cloud Console and save as `credentials.json`:

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Select your project
3. Go to "APIs & Services" → "Credentials"
4. Click "Create Credentials" → "OAuth 2.0 Client IDs"
5. Choose "Desktop application"
6. Download the JSON file
7. Save as `credentials.json` in the project root

### 3. Update Demo Email in Settings

Edit `config/settings.py` to set your demo email:

```python
# config/settings.py
class Config:
    # ... existing code ...
    
    # Demo settings - UPDATE THIS LINE
    DEMO_EMAIL = 'devfest.email.demo@gmail.com'  # Replace with your email
    DEMO_INTERVAL_SECONDS = 10
```

## Step-by-Step Setup

### Step 1: Create Environment File
```bash
# Create .env file in project root
touch .env
```

### Step 2: Add Your Credentials to .env
```bash
# Edit .env file with your actual values
GOOGLE_CLOUD_PROJECT=my-email-ai-project
GMAIL_CREDENTIALS=credentials.json
DEMO_EMAIL=devfest.email.demo@gmail.com
```

### Step 3: Download Gmail OAuth Credentials
1. Go to Google Cloud Console
2. Enable Gmail API
3. Create OAuth 2.0 credentials
4. Download as `credentials.json`

### Step 4: Test Configuration
```bash
# Test your setup
python scripts/gmail_oauth_setup.py
```

## File Locations

```
email_ai_demo/
├── .env                          # ← Your environment variables
├── credentials.json              # ← Your Gmail OAuth credentials
├── config/settings.py           # ← Update DEMO_EMAIL here
└── src/services/gmail_service.py # ← Gmail service implementation
```

## Required Files

1. **`.env`** - Environment variables with your project ID and email
2. **`credentials.json`** - Gmail OAuth credentials from Google Cloud Console
3. **Updated `config/settings.py`** - Your demo email address

## Testing Your Setup

Run these commands to test your configuration:

```bash
# Test Gmail OAuth setup
python scripts/gmail_oauth_setup.py

# Test Gmail service
python test_gmail_demo.py

# Run full demo
python run_demo.py
```

## Troubleshooting

### Common Issues:

1. **"Credentials file not found"**
   - Make sure `credentials.json` is in the project root
   - Download from Google Cloud Console

2. **"Authentication failed"**
   - Check your Google Cloud Project ID in `.env`
   - Ensure Gmail API is enabled

3. **"Demo email not working"**
   - Update `DEMO_EMAIL` in `config/settings.py`
   - Make sure the email exists and is accessible

### Debug Mode:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```
