# config/settings.py
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    GOOGLE_CLOUD_PROJECT = os.getenv('GOOGLE_CLOUD_PROJECT')
    VERTEX_AI_LOCATION = os.getenv('VERTEX_AI_LOCATION', 'us-central1')
    BIGQUERY_DATASET = os.getenv('BIGQUERY_DATASET', 'email_analytics')
    SLACK_WEBHOOK_URL = os.getenv('SLACK_WEBHOOK_URL')
    
    # Gmail API settings
    GMAIL_SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
    GMAIL_CREDENTIALS_FILE = os.getenv('GMAIL_CREDENTIALS')
    
    # Demo settings - UPDATE THIS WITH YOUR ACTUAL EMAIL
    DEMO_EMAIL = os.getenv('DEMO_EMAIL', 'devfest.email.demo@gmail.com')  # Set in .env file
    DEMO_INTERVAL_SECONDS = 10  # Check for new emails every 10 seconds