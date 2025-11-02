"""
Email Processor - Main processing logic
Coordinates Gmail service, classification, and analytics
"""

import logging
from typing import List, Optional
from datetime import datetime

from services.gmail_service import GmailService, EmailData
from services.tracking_service import TrackingService
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from config import EMAIL_CATEGORIES, DEMO_MODE
from classifiers.ai_classifier import HybridClassifier
from analytics import AnalyticsEngine

logger = logging.getLogger(__name__)


class ProcessedEmail:
    """Data class for processed email results"""
    
    def __init__(self, email_data: EmailData, category: str, confidence: float, 
                 tracking_number: str, priority: str, response_due: datetime,
                 processing_time_ms: int, actions_taken: List[str]):
        self.email_data = email_data
        self.category = category
        self.confidence = confidence
        self.tracking_number = tracking_number
        self.priority = priority
        self.response_due = response_due
        self.processing_time_ms = processing_time_ms
        self.actions_taken = actions_taken
        
        # Convenience properties
        self.sender = email_data.sender
        self.subject = email_data.subject
        self.body = email_data.body
        self.date = email_data.date
        self.message_id = email_data.message_id


class EmailProcessor:
    """Main email processing coordinator"""
    
    def __init__(self, project_id: str = None):
        """Initialize email processor"""
        self.gmail_service = GmailService()
        self.ai_classifier = HybridClassifier(project_id=project_id)
        self.analytics = AnalyticsEngine(project_id=project_id)
        self.tracking_service = TrackingService(project_id=project_id)
        self.processing_stats = {
            'total_processed': 0,
            'categories': {},
            'avg_processing_time': 0
        }
        
        logger.info("Email processor initialized with AI classifier, analytics, and enhanced tracking")
    
    def authenticate(self) -> bool:
        """Authenticate with Gmail service"""
        return self.gmail_service.authenticate()
    
    def process_inbox(self, max_emails: int = 10, query: str = None) -> List[ProcessedEmail]:
        """
        Process emails from Gmail inbox
        
        Args:
            max_emails: Maximum number of emails to process
            query: Gmail search query
            
        Returns:
            List[ProcessedEmail]: List of processed emails
        """
        logger.info(f"Processing inbox (max: {max_emails})")
        
        try:
            # Fetch emails from Gmail
            emails = self.gmail_service.fetch_emails(max_results=max_emails, query=query)
            logger.info(f"Fetched {len(emails)} emails from Gmail")
            
            # Process each email
            processed_emails = []
            for email in emails:
                try:
                    processed = self._process_single_email(email)
                    if processed:
                        processed_emails.append(processed)
                except Exception as e:
                    logger.error(f"Failed to process email {email.message_id}: {e}")
                    continue
            
            # Update statistics
            self._update_stats(processed_emails)
            
            logger.info(f"Successfully processed {len(processed_emails)} emails")
            return processed_emails
            
        except Exception as e:
            logger.error(f"Error processing inbox: {e}")
            raise
    
    def _process_single_email(self, email_data: EmailData) -> Optional[ProcessedEmail]:
        """
        Process a single email
        
        Args:
            email_data: Raw email data from Gmail
            
        Returns:
            ProcessedEmail: Processed email result
        """
        start_time = datetime.now()
        
        try:
            # Classify email and get details
            category, confidence, classification_details = self._classify_email(email_data)
            
            # Generate enhanced tracking number
            tracking_number = self.tracking_service.generate_enhanced_tracking_number(category, email_data)
            
            # Determine priority
            priority = EMAIL_CATEGORIES[category]['priority']
            
            # Calculate response due date
            response_hours = EMAIL_CATEGORIES[category]['response_hours']
            response_due = email_data.date + timedelta(hours=response_hours)
            
            # Determine actions taken
            actions_taken = self._determine_actions(category, priority)
            
            # Calculate processing time
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            # Create processed email
            processed = ProcessedEmail(
                email_data=email_data,
                category=category,
                confidence=confidence,
                tracking_number=tracking_number,
                priority=priority,
                response_due=response_due,
                processing_time_ms=int(processing_time),
                actions_taken=actions_taken
            )
            
            # Log to analytics (BigQuery or demo mode)
            self.analytics.log_email_processing(processed, classification_details)
            
            logger.info(f"Processed email {email_data.message_id}: {category} ({confidence:.2%})")
            return processed
            
        except Exception as e:
            logger.error(f"Error processing email {email_data.message_id}: {e}")
            return None
    
    def _classify_email(self, email_data: EmailData) -> tuple:
        """
        Classify email using hybrid AI approach
        
        Args:
            email_data: Email data to classify
            
        Returns:
            tuple: (category, confidence, classification_details)
        """
        try:
            # Use hybrid AI classifier
            category, confidence, details = self.ai_classifier.classify_email(email_data)
            
            # Log classification details
            method = details.get('method', 'unknown')
            processing_time = details.get('processing_time_ms', 0)
            
            logger.info(f"Email classified: {category} ({confidence:.2%}) using {method} in {processing_time:.0f}ms")
            
            return category, confidence, details
            
        except Exception as e:
            logger.error(f"AI classification error: {e}")
            # Fallback to simple keyword matching
            category, confidence = self._fallback_classification(email_data)
            return category, confidence, {'method': 'fallback', 'error': str(e)}
    
    def _fallback_classification(self, email_data: EmailData) -> tuple:
        """Fallback classification using simple keyword matching"""
        text = f"{email_data.subject} {email_data.body}".lower()
        
        best_category = 'CUSTOMER_INQUIRY'  # Default
        best_score = 0
        
        for category, config in EMAIL_CATEGORIES.items():
            keywords = config['keywords']
            score = sum(1 for keyword in keywords if keyword in text)
            
            if score > best_score:
                best_score = score
                best_category = category
        
        # Calculate confidence based on keyword matches
        max_possible_score = len(EMAIL_CATEGORIES[best_category]['keywords'])
        confidence = min(best_score / max_possible_score, 1.0) if max_possible_score > 0 else 0.5
        
        logger.info(f"Fallback classification: {best_category} ({confidence:.2%})")
        return best_category, confidence
    
    def validate_tracking_number(self, tracking_number: str) -> tuple:
        """
        Validate tracking number format and uniqueness
        
        Args:
            tracking_number: Tracking number to validate
            
        Returns:
            tuple: (is_valid, error_message)
        """
        return self.tracking_service.validate_tracking_number(tracking_number)
    
    def get_tracking_stats(self) -> dict:
        """Get tracking statistics"""
        return self.tracking_service.get_tracking_stats()
    
    def search_tracking_numbers(self, query: str = None, category: str = None) -> List[str]:
        """
        Search for tracking numbers
        
        Args:
            query: Search query
            category: Filter by category
            
        Returns:
            List[str]: Matching tracking numbers
        """
        return self.tracking_service.search_tracking_numbers(query, category)
    
    def _determine_actions(self, category: str, priority: str) -> List[str]:
        """
        Determine actions to take based on category and priority
        
        Args:
            category: Email category
            priority: Email priority
            
        Returns:
            List[str]: Actions to take
        """
        actions = ['classified', 'tracking_assigned']
        
        if priority == 'CRITICAL':
            actions.extend(['urgent_alert', 'immediate_notification'])
        elif priority == 'HIGH':
            actions.extend(['priority_notification'])
        
        if category == 'SALES_OPPORTUNITY':
            actions.append('crm_lead_created')
        elif category == 'SUPPORT_REQUEST':
            actions.append('support_ticket_created')
        elif category == 'COMPLAINT':
            actions.extend(['escalation_alert', 'manager_notification'])
        
        return actions
    
    def _update_stats(self, processed_emails: List[ProcessedEmail]):
        """Update processing statistics"""
        self.processing_stats['total_processed'] += len(processed_emails)
        
        # Update category counts
        for email in processed_emails:
            category = email.category
            if category not in self.processing_stats['categories']:
                self.processing_stats['categories'][category] = 0
            self.processing_stats['categories'][category] += 1
        
        # Update average processing time
        if processed_emails:
            total_time = sum(email.processing_time_ms for email in processed_emails)
            avg_time = total_time / len(processed_emails)
            self.processing_stats['avg_processing_time'] = avg_time
    
    def get_stats(self) -> dict:
        """Get processing statistics"""
        stats = self.processing_stats.copy()
        
        # Add AI classifier stats
        ai_stats = self.ai_classifier.get_classification_stats()
        stats['ai_classifier'] = ai_stats
        
        return stats
    
    def is_ready(self) -> bool:
        """Check if processor is ready"""
        return self.gmail_service.is_authenticated()


# Import timedelta for response due calculation
from datetime import timedelta
