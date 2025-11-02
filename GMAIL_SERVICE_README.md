# Gmail Service Implementation

## Overview

The Gmail Service provides OAuth 2.0 authentication and email fetching capabilities for the Email AI Platform. It handles secure authentication with Gmail API and provides methods to fetch, parse, and process emails.

## Features Implemented

### ✅ Core Functionality
- **OAuth 2.0 Authentication**: Secure authentication with Gmail API
- **Email Fetching**: Retrieve emails from Gmail inbox with customizable queries
- **Email Parsing**: Extract sender, subject, body, date, and labels
- **Token Management**: Automatic token refresh and storage
- **Error Handling**: Comprehensive error handling and logging

### ✅ Key Components

#### 1. GmailService Class
```python
from src.services.gmail_service import GmailService

# Initialize service
gmail = GmailService(credentials_file='credentials.json', token_file='token.json')

# Authenticate
gmail.authenticate()

# Fetch emails
emails = gmail.fetch_emails(max_results=10, query='is:unread')
```

#### 2. EmailData Class
```python
# Each email is returned as an EmailData object
email = emails[0]
print(f"From: {email.sender}")
print(f"Subject: {email.subject}")
print(f"Body: {email.body}")
print(f"Date: {email.date}")
print(f"Labels: {email.labels}")
```

#### 3. Email Processing Integration
```python
from src.processor import EmailProcessor

# Initialize processor (uses Gmail service internally)
processor = EmailProcessor()
processor.authenticate()

# Process emails with AI classification
processed_emails = processor.process_inbox(max_emails=10)
```

## Setup Instructions

### 1. Prerequisites
- Python 3.9+
- Google Cloud Project with Gmail API enabled
- OAuth 2.0 credentials file

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Set Up Gmail OAuth
```bash
# Download OAuth credentials from Google Cloud Console
# Save as 'credentials.json' in project root

# Run OAuth setup script
python scripts/gmail_oauth_setup.py
```

### 4. Test Gmail Service
```bash
# Test Gmail service functionality
python test_gmail_demo.py

# Or run the OAuth setup script
python scripts/gmail_oauth_setup.py
```

## API Reference

### GmailService Methods

#### `authenticate() -> bool`
Authenticate with Gmail API using OAuth 2.0
- Returns: True if successful, False otherwise
- Automatically handles token refresh

#### `fetch_emails(max_results=10, query=None) -> List[EmailData]`
Fetch emails from Gmail inbox
- `max_results`: Maximum number of emails to fetch
- `query`: Gmail search query (e.g., 'is:unread', 'from:example@gmail.com')
- Returns: List of EmailData objects

#### `test_connection() -> bool`
Test Gmail API connection
- Returns: True if connection successful

#### `mark_as_read(message_id) -> bool`
Mark an email as read
- `message_id`: Gmail message ID
- Returns: True if successful

#### `add_label(message_id, label_id) -> bool`
Add a label to an email
- `message_id`: Gmail message ID
- `label_id`: Gmail label ID
- Returns: True if successful

#### `get_labels() -> List[Dict]`
Get list of available labels
- Returns: List of label information

### EmailData Properties

- `message_id`: Gmail message ID
- `thread_id`: Gmail thread ID
- `sender`: Email sender
- `subject`: Email subject
- `body`: Email body text
- `date`: Email date (datetime object)
- `labels`: List of Gmail labels
- `raw_data`: Raw Gmail API response

## Usage Examples

### Basic Email Fetching
```python
from src.services.gmail_service import GmailService

# Initialize and authenticate
gmail = GmailService()
gmail.authenticate()

# Fetch unread emails
emails = gmail.fetch_emails(max_results=5, query='is:unread')

# Process each email
for email in emails:
    print(f"From: {email.sender}")
    print(f"Subject: {email.subject}")
    print(f"Body: {email.body[:100]}...")
```

### Email Processing with AI
```python
from src.processor import EmailProcessor

# Initialize processor
processor = EmailProcessor()
processor.authenticate()

# Process emails with AI classification
processed_emails = processor.process_inbox(max_emails=10)

# View results
for email in processed_emails:
    print(f"Tracking: {email.tracking_number}")
    print(f"Category: {email.category}")
    print(f"Priority: {email.priority}")
    print(f"Confidence: {email.confidence:.2%}")
```

### Analytics Integration
```python
from src.analytics import DemoAnalytics

# Initialize analytics
analytics = DemoAnalytics()

# Log processed emails
for email in processed_emails:
    analytics.log_email_processing(email)

# Get statistics
stats = analytics.get_processing_stats(days=30)
print(f"Total emails: {stats['total_emails']}")
print(f"Average confidence: {stats['avg_confidence']:.2%}")
```

## Error Handling

The Gmail service includes comprehensive error handling:

- **Authentication Errors**: Clear messages for OAuth issues
- **API Rate Limits**: Automatic retry logic
- **Network Errors**: Graceful degradation
- **Parsing Errors**: Skip problematic emails and continue

## Security Considerations

- **OAuth 2.0**: Secure authentication flow
- **Token Storage**: Encrypted token storage
- **Scope Limitation**: Read-only Gmail access
- **Credential Management**: Secure credential file handling

## Troubleshooting

### Common Issues

1. **Authentication Failed**
   ```bash
   # Delete token and re-authenticate
   rm token.json
   python scripts/gmail_oauth_setup.py
   ```

2. **Credentials File Not Found**
   - Download OAuth credentials from Google Cloud Console
   - Save as `credentials.json` in project root

3. **API Rate Limits**
   - Gmail API: 1 billion requests/day (free tier)
   - Implement exponential backoff for high volume

4. **Permission Errors**
   - Ensure Gmail API is enabled in Google Cloud Console
   - Check OAuth scopes in credentials file

### Debug Mode
```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Enable detailed logging
gmail = GmailService()
gmail.authenticate()
```

## Next Steps

The Gmail service is now ready for integration with:

1. **AI Classifier**: Hybrid keyword + Vertex AI approach
2. **Tracking Generator**: Sequential tracking numbers
3. **Business Rules**: Category-specific automation
4. **Analytics Engine**: BigQuery-powered insights

## Files Created

- `src/services/gmail_service.py` - Core Gmail service implementation
- `src/processor.py` - Email processing coordinator
- `src/analytics.py` - Analytics engine
- `src/config.py` - Email categories and configuration
- `scripts/gmail_oauth_setup.py` - OAuth setup script
- `scripts/test_gmail_service.py` - Gmail service test script
- `test_gmail_demo.py` - Complete demo script
- `.env.example` - Environment variables template
