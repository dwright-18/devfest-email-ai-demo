"""
Gmail Service - OAuth 2.0 Authentication and Email Fetching
Handles Gmail API authentication and email retrieval
"""

import os
import base64
import json
import logging
from datetime import datetime
from typing import List, Dict, Optional, Any
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / 'config'))
from settings import Config

logger = logging.getLogger(__name__)


class EmailData:
    """Data class for email information"""
    
    def __init__(self, message_id: str, thread_id: str, sender: str, 
                 subject: str, body: str, date: datetime, labels: List[str]):
        self.message_id = message_id
        self.thread_id = thread_id
        self.sender = sender
        self.subject = subject
        self.body = body
        self.date = date
        self.labels = labels
        self.raw_data = None  # Store raw email data for processing


class GmailService:
    """Gmail API service with OAuth 2.0 authentication"""
    
    def __init__(self, credentials_file: str = None, token_file: str = 'token.json'):
        """
        Initialize Gmail service
        
        Args:
            credentials_file: Path to OAuth credentials JSON file
            token_file: Path to store/load OAuth token
        """
        self.credentials_file = credentials_file or Config.GMAIL_CREDENTIALS_FILE
        self.token_file = token_file
        self.service = None
        self.credentials = None
        
        # Gmail API scopes
        self.scopes = Config.GMAIL_SCOPES
        
        logger.info("Gmail service initialized")
    
    def authenticate(self) -> bool:
        """
        Authenticate with Gmail API using OAuth 2.0
        
        Returns:
            bool: True if authentication successful, False otherwise
        """
        try:
            # Load existing token if available
            if os.path.exists(self.token_file):
                self.credentials = Credentials.from_authorized_user_file(
                    self.token_file, self.scopes
                )
                logger.info("Loaded existing credentials from token file")
            
            # If no valid credentials, get new ones
            if not self.credentials or not self.credentials.valid:
                if self.credentials and self.credentials.expired and self.credentials.refresh_token:
                    logger.info("Refreshing expired credentials")
                    self.credentials.refresh(Request())
                else:
                    logger.info("Starting OAuth flow")
                    if not self.credentials_file or not os.path.exists(self.credentials_file):
                        raise FileNotFoundError(
                            f"Credentials file not found: {self.credentials_file}. "
                            "Please download OAuth credentials from Google Cloud Console."
                        )
                    
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_file, self.scopes
                    )
                    self.credentials = flow.run_local_server(port=0)
                
                # Save credentials for next run
                with open(self.token_file, 'w') as token:
                    token.write(self.credentials.to_json())
                logger.info("Credentials saved to token file")
            
            # Build Gmail service
            self.service = build('gmail', 'v1', credentials=self.credentials)
            logger.info("Gmail service authenticated successfully")
            return True
            
        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            return False
    
    def fetch_emails(self, max_results: int = 10, query: str = None) -> List[EmailData]:
        """
        Fetch emails from Gmail inbox
        
        Args:
            max_results: Maximum number of emails to fetch
            query: Gmail search query (e.g., 'is:unread', 'from:example@gmail.com')
            
        Returns:
            List[EmailData]: List of email data objects
        """
        if not self.service:
            if not self.authenticate():
                raise Exception("Gmail service not authenticated")
        
        try:
            # Build search query
            search_query = query or 'in:inbox'
            logger.info(f"Fetching emails with query: {search_query}")
            
            # Get list of messages
            results = self.service.users().messages().list(
                userId='me',
                q=search_query,
                maxResults=max_results
            ).execute()
            
            messages = results.get('messages', [])
            logger.info(f"Found {len(messages)} messages")
            
            # Fetch detailed email data
            emails = []
            for message in messages:
                try:
                    email_data = self._fetch_email_details(message['id'])
                    if email_data:
                        emails.append(email_data)
                except Exception as e:
                    logger.warning(f"Failed to fetch email {message['id']}: {e}")
                    continue
            
            logger.info(f"Successfully fetched {len(emails)} emails")
            return emails
            
        except HttpError as e:
            logger.error(f"Gmail API error: {e}")
            raise
        except Exception as e:
            logger.error(f"Error fetching emails: {e}")
            raise
    
    def _fetch_email_details(self, message_id: str) -> Optional[EmailData]:
        """
        Fetch detailed information for a specific email
        
        Args:
            message_id: Gmail message ID
            
        Returns:
            EmailData: Parsed email data or None if failed
        """
        try:
            # Get message details
            message = self.service.users().messages().get(
                userId='me',
                id=message_id,
                format='full'
            ).execute()
            
            # Extract headers
            headers = message['payload'].get('headers', [])
            header_dict = {h['name'].lower(): h['value'] for h in headers}
            
            # Extract basic info
            sender = header_dict.get('from', 'Unknown')
            subject = header_dict.get('subject', 'No Subject')
            date_str = header_dict.get('date', '')
            
            # Parse date
            try:
                from email.utils import parsedate_to_datetime
                date = parsedate_to_datetime(date_str)
            except:
                date = datetime.now()
            
            # Extract body
            body = self._extract_email_body(message['payload'])
            
            # Extract labels
            labels = message.get('labelIds', [])
            
            # Create EmailData object
            email_data = EmailData(
                message_id=message_id,
                thread_id=message['threadId'],
                sender=sender,
                subject=subject,
                body=body,
                date=date,
                labels=labels
            )
            
            # Store raw data for processing
            email_data.raw_data = message
            
            return email_data
            
        except Exception as e:
            logger.error(f"Error parsing email {message_id}: {e}")
            return None
    
    def _extract_email_body(self, payload: Dict[str, Any]) -> str:
        """
        Extract email body text from Gmail API payload
        
        Args:
            payload: Gmail API message payload
            
        Returns:
            str: Email body text
        """
        body = ""
        
        def extract_text_from_part(part):
            nonlocal body
            if part.get('mimeType') == 'text/plain':
                data = part.get('body', {}).get('data', '')
                if data:
                    try:
                        decoded = base64.urlsafe_b64decode(data).decode('utf-8')
                        body += decoded + "\n"
                    except:
                        pass
            elif part.get('mimeType') == 'text/html':
                data = part.get('body', {}).get('data', '')
                if data:
                    try:
                        decoded = base64.urlsafe_b64decode(data).decode('utf-8')
                        # Simple HTML to text conversion
                        import re
                        text = re.sub(r'<[^>]+>', '', decoded)
                        body += text + "\n"
                    except:
                        pass
            elif part.get('parts'):
                for subpart in part['parts']:
                    extract_text_from_part(subpart)
        
        # Handle multipart messages
        if payload.get('parts'):
            for part in payload['parts']:
                extract_text_from_part(part)
        else:
            # Handle single part messages
            extract_text_from_part(payload)
        
        return body.strip()
    
    def mark_as_read(self, message_id: str) -> bool:
        """
        Mark an email as read
        
        Args:
            message_id: Gmail message ID
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            logger.info(f"Marked email {message_id} as read")
            return True
        except Exception as e:
            logger.error(f"Failed to mark email as read: {e}")
            return False
    
    def add_label(self, message_id: str, label_id: str) -> bool:
        """
        Add a label to an email
        
        Args:
            message_id: Gmail message ID
            label_id: Gmail label ID
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'addLabelIds': [label_id]}
            ).execute()
            logger.info(f"Added label {label_id} to email {message_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to add label: {e}")
            return False
    
    def get_labels(self) -> List[Dict[str, str]]:
        """
        Get list of available labels
        
        Returns:
            List[Dict]: List of label information
        """
        try:
            results = self.service.users().labels().list(userId='me').execute()
            labels = results.get('labels', [])
            return labels
        except Exception as e:
            logger.error(f"Failed to get labels: {e}")
            return []
    
    def is_authenticated(self) -> bool:
        """
        Check if service is authenticated
        
        Returns:
            bool: True if authenticated, False otherwise
        """
        return self.service is not None
    
    def test_connection(self) -> bool:
        """
        Test Gmail API connection
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            if not self.is_authenticated():
                return False
            
            # Try to get user profile
            profile = self.service.users().getProfile(userId='me').execute()
            logger.info(f"Connected to Gmail account: {profile.get('emailAddress')}")
            return True
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
