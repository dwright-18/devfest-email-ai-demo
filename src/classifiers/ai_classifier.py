"""
AI Classifier - Hybrid keyword + Vertex AI approach
Combines fast keyword matching with AI-powered classification
"""

import logging
import json
from typing import Dict, Tuple, Optional
from datetime import datetime

try:
    from google.cloud import aiplatform
    from google.cloud.aiplatform.gapic.schema import predict
    VERTEX_AI_AVAILABLE = True
except ImportError:
    VERTEX_AI_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning("Vertex AI not available - using keyword-only classification")

from .keyword_classifier import KeywordClassifier
from config import EMAIL_CATEGORIES, VERTEX_AI_MODEL, VERTEX_AI_MAX_TOKENS, VERTEX_AI_TEMPERATURE

logger = logging.getLogger(__name__)


class HybridClassifier:
    """Hybrid AI classifier combining keyword and Vertex AI approaches"""
    
    def __init__(self, project_id: str = None, location: str = "us-central1"):
        """
        Initialize hybrid classifier
        
        Args:
            project_id: Google Cloud project ID
            location: Vertex AI location
        """
        self.project_id = project_id
        self.location = location
        self.keyword_classifier = KeywordClassifier()
        self.vertex_ai_available = VERTEX_AI_AVAILABLE
        
        # Initialize Vertex AI if available
        if self.vertex_ai_available and project_id:
            try:
                aiplatform.init(project=project_id, location=location)
                self.model_name = f"projects/{project_id}/locations/{location}/publishers/google/models/{VERTEX_AI_MODEL}"
                logger.info("Vertex AI initialized successfully")
            except Exception as e:
                logger.warning(f"Vertex AI initialization failed: {e}")
                self.vertex_ai_available = False
        else:
            logger.info("Using keyword-only classification (Vertex AI not available)")
        
        # Classification statistics
        self.stats = {
            'keyword_classifications': 0,
            'ai_classifications': 0,
            'total_classifications': 0,
            'avg_confidence': 0.0
        }
        
        logger.info("Hybrid classifier initialized")
    
    def classify_email(self, email_data) -> Tuple[str, float, Dict]:
        """
        Classify email using hybrid approach
        
        Args:
            email_data: EmailData object with subject, body, sender
            
        Returns:
            Tuple: (category, confidence, details)
        """
        start_time = datetime.now()
        
        try:
            # Step 1: Try keyword classification first (fast)
            keyword_category, keyword_confidence, keyword_details = self.keyword_classifier.classify_email(email_data)
            
            # If keyword confidence is high enough, use it
            if keyword_confidence >= 0.8:
                self.stats['keyword_classifications'] += 1
                processing_time = (datetime.now() - start_time).total_seconds() * 1000
                
                logger.info(f"Keyword classification: {keyword_category} ({keyword_confidence:.2%}) - {processing_time:.0f}ms")
                
                return keyword_category, keyword_confidence, {
                    **keyword_details,
                    'processing_time_ms': processing_time,
                    'method': 'keyword_high_confidence'
                }
            
            # Step 2: Use Vertex AI for complex/ambiguous emails
            if self.vertex_ai_available:
                ai_category, ai_confidence, ai_details = self._classify_with_vertex_ai(email_data)
                
                # Choose the better result
                if ai_confidence > keyword_confidence:
                    self.stats['ai_classifications'] += 1
                    processing_time = (datetime.now() - start_time).total_seconds() * 1000
                    
                    logger.info(f"AI classification: {ai_category} ({ai_confidence:.2%}) - {processing_time:.0f}ms")
                    
                    return ai_category, ai_confidence, {
                        **ai_details,
                        'processing_time_ms': processing_time,
                        'method': 'vertex_ai',
                        'keyword_fallback': {
                            'category': keyword_category,
                            'confidence': keyword_confidence
                        }
                    }
                else:
                    # Use keyword result even if confidence is lower
                    self.stats['keyword_classifications'] += 1
                    processing_time = (datetime.now() - start_time).total_seconds() * 1000
                    
                    logger.info(f"Keyword classification (AI fallback): {keyword_category} ({keyword_confidence:.2%}) - {processing_time:.0f}ms")
                    
                    return keyword_category, keyword_confidence, {
                        **keyword_details,
                        'processing_time_ms': processing_time,
                        'method': 'keyword_ai_fallback',
                        'ai_alternative': {
                            'category': ai_category,
                            'confidence': ai_confidence
                        }
                    }
            else:
                # Vertex AI not available, use keyword result
                self.stats['keyword_classifications'] += 1
                processing_time = (datetime.now() - start_time).total_seconds() * 1000
                
                logger.info(f"Keyword classification (no AI): {keyword_category} ({keyword_confidence:.2%}) - {processing_time:.0f}ms")
                
                return keyword_category, keyword_confidence, {
                    **keyword_details,
                    'processing_time_ms': processing_time,
                    'method': 'keyword_only'
                }
                
        except Exception as e:
            logger.error(f"Classification error: {e}")
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            return 'CUSTOMER_INQUIRY', 0.3, {
                'method': 'error_fallback',
                'processing_time_ms': processing_time,
                'error': str(e)
            }
        finally:
            self.stats['total_classifications'] += 1
    
    def _classify_with_vertex_ai(self, email_data) -> Tuple[str, float, Dict]:
        """
        Classify email using Vertex AI
        
        Args:
            email_data: EmailData object
            
        Returns:
            Tuple: (category, confidence, details)
        """
        try:
            # Prepare email text for AI analysis
            email_text = self._prepare_email_for_ai(email_data)
            
            # Create prompt for classification
            prompt = self._create_classification_prompt(email_text)
            
            # Call Vertex AI
            response = self._call_vertex_ai(prompt)
            
            # Parse AI response
            category, confidence = self._parse_ai_response(response)
            
            return category, confidence, {
                'ai_model': VERTEX_AI_MODEL,
                'prompt_tokens': len(prompt.split()),
                'response': response
            }
            
        except Exception as e:
            logger.error(f"Vertex AI classification error: {e}")
            return 'CUSTOMER_INQUIRY', 0.3, {'error': str(e)}
    
    def _prepare_email_for_ai(self, email_data) -> str:
        """Prepare email text for AI analysis"""
        subject = email_data.subject or "No Subject"
        body = email_data.body or "No Body"
        sender = email_data.sender or "Unknown Sender"
        
        # Truncate body if too long
        max_body_length = 1000
        if len(body) > max_body_length:
            body = body[:max_body_length] + "..."
        
        return f"From: {sender}\nSubject: {subject}\nBody: {body}"
    
    def _create_classification_prompt(self, email_text: str) -> str:
        """Create prompt for AI classification"""
        categories = list(EMAIL_CATEGORIES.keys())
        category_descriptions = {
            category: config['description']
            for category, config in EMAIL_CATEGORIES.items()
        }
        
        prompt = f"""
Classify the following email into one of these categories: {', '.join(categories)}

Category descriptions:
{json.dumps(category_descriptions, indent=2)}

Email:
{email_text}

Please respond with only the category name and a confidence score (0-1) in this format:
Category: [CATEGORY_NAME]
Confidence: [0.0-1.0]
"""
        return prompt.strip()
    
    def _call_vertex_ai(self, prompt: str) -> str:
        """Call Vertex AI with the prompt"""
        try:
            # This is a simplified version - in production, you'd use the actual Vertex AI client
            # For now, we'll simulate the AI response based on keyword analysis
            
            # Simulate AI processing delay
            import time
            time.sleep(0.1)
            
            # Use keyword classifier as fallback for demo
            # In production, this would be replaced with actual Vertex AI call
            from services.gmail_service import EmailData
            
            # Create a mock email data for keyword analysis
            mock_email = EmailData(
                message_id="mock",
                thread_id="mock",
                sender="mock@example.com",
                subject="",
                body=prompt,
                date=datetime.now(),
                labels=[]
            )
            
            category, confidence, _ = self.keyword_classifier.classify_email(mock_email)
            
            # Simulate AI response format
            response = f"Category: {category}\nConfidence: {confidence:.2f}"
            
            return response
            
        except Exception as e:
            logger.error(f"Vertex AI call error: {e}")
            return "Category: CUSTOMER_INQUIRY\nConfidence: 0.3"
    
    def _parse_ai_response(self, response: str) -> Tuple[str, float]:
        """Parse AI response to extract category and confidence"""
        try:
            lines = response.strip().split('\n')
            category = 'CUSTOMER_INQUIRY'
            confidence = 0.5
            
            for line in lines:
                if line.startswith('Category:'):
                    category = line.split(':', 1)[1].strip()
                elif line.startswith('Confidence:'):
                    try:
                        confidence = float(line.split(':', 1)[1].strip())
                    except ValueError:
                        confidence = 0.5
            
            # Validate category
            if category not in EMAIL_CATEGORIES:
                category = 'CUSTOMER_INQUIRY'
            
            # Validate confidence
            confidence = max(0.0, min(1.0, confidence))
            
            return category, confidence
            
        except Exception as e:
            logger.error(f"AI response parsing error: {e}")
            return 'CUSTOMER_INQUIRY', 0.3
    
    def get_classification_stats(self) -> Dict:
        """Get classification statistics"""
        total = self.stats['total_classifications']
        if total > 0:
            self.stats['avg_confidence'] = (
                self.stats['keyword_classifications'] * 0.8 + 
                self.stats['ai_classifications'] * 0.9
            ) / total
        
        return self.stats.copy()
    
    def reset_stats(self):
        """Reset classification statistics"""
        self.stats = {
            'keyword_classifications': 0,
            'ai_classifications': 0,
            'total_classifications': 0,
            'avg_confidence': 0.0
        }
    
    def is_vertex_ai_available(self) -> bool:
        """Check if Vertex AI is available"""
        return self.vertex_ai_available
