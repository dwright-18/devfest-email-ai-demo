"""
Keyword Classifier - Fast keyword-based email classification
Provides quick classification using predefined keyword patterns
"""

import re
import logging
from typing import Dict, Tuple, List
from datetime import datetime

from config import EMAIL_CATEGORIES

logger = logging.getLogger(__name__)


class KeywordClassifier:
    """Fast keyword-based email classifier"""
    
    def __init__(self):
        """Initialize keyword classifier"""
        self.keyword_patterns = self._build_keyword_patterns()
        self.confidence_threshold = 0.7  # Minimum confidence for keyword classification
        
        logger.info("Keyword classifier initialized")
    
    def _build_keyword_patterns(self) -> Dict[str, Dict]:
        """Build keyword patterns from email categories"""
        patterns = {}
        
        for category, config in EMAIL_CATEGORIES.items():
            keywords = config['keywords']
            
            # Create regex patterns for better matching
            keyword_patterns = []
            for keyword in keywords:
                # Create word boundary patterns
                pattern = r'\b' + re.escape(keyword.lower()) + r'\b'
                keyword_patterns.append(pattern)
            
            patterns[category] = {
                'keywords': keywords,
                'patterns': keyword_patterns,
                'priority': config['priority'],
                'response_hours': config['response_hours']
            }
        
        logger.info(f"Built keyword patterns for {len(patterns)} categories")
        return patterns
    
    def classify_email(self, email_data) -> Tuple[str, float, Dict]:
        """
        Classify email using keyword matching
        
        Args:
            email_data: EmailData object with subject, body, sender
            
        Returns:
            Tuple: (category, confidence, details)
        """
        try:
            # Extract text for analysis
            text = self._extract_text(email_data)
            
            # Score each category
            category_scores = {}
            category_details = {}
            
            # Extract subject separately for subject-based boosting
            subject = (email_data.subject or "").lower()
            
            for category, pattern_data in self.keyword_patterns.items():
                score, details = self._score_category(text, category, pattern_data, subject)
                category_scores[category] = score
                category_details[category] = details
            
            # Find best match
            if not category_scores:
                return 'CUSTOMER_INQUIRY', 0.5, {'method': 'keyword', 'reason': 'no_keywords_found'}
            
            best_category = max(category_scores.items(), key=lambda x: x[1])
            category, confidence = best_category
            
            # Check if confidence meets threshold
            if confidence >= self.confidence_threshold:
                logger.info(f"Keyword classification: {category} ({confidence:.2%})")
                return category, confidence, {
                    'method': 'keyword',
                    'scores': category_scores,
                    'details': category_details[category]
                }
            else:
                # Low confidence - return default with low confidence
                logger.info(f"Low keyword confidence: {confidence:.2%}, returning default")
                return 'CUSTOMER_INQUIRY', confidence, {
                    'method': 'keyword',
                    'reason': 'low_confidence',
                    'scores': category_scores
                }
                
        except Exception as e:
            logger.error(f"Keyword classification error: {e}")
            return 'CUSTOMER_INQUIRY', 0.3, {'method': 'keyword', 'error': str(e)}
    
    def _extract_text(self, email_data) -> str:
        """Extract and clean text from email data"""
        # Combine subject and body
        subject = email_data.subject or ""
        body = email_data.body or ""
        
        # Clean and normalize text
        text = f"{subject} {body}".lower()
        
        # Remove extra whitespace and normalize
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    def _score_category(self, text: str, category: str, pattern_data: Dict, subject: str = "") -> Tuple[float, Dict]:
        """
        Score a category based on keyword matches
        
        Args:
            text: Email text to analyze
            category: Category name
            pattern_data: Pattern data for the category
            subject: Email subject line (for subject-based boosting)
            
        Returns:
            Tuple: (score, details)
        """
        keywords = pattern_data['keywords']
        patterns = pattern_data['patterns']
        
        # Count keyword matches
        matches = 0
        matched_keywords = []
        subject_matches = 0
        
        for i, pattern in enumerate(patterns):
            if re.search(pattern, text, re.IGNORECASE):
                matches += 1
                matched_keywords.append(keywords[i])
                # Check if this keyword also appears in subject
                if subject and keywords[i].lower() in subject:
                    subject_matches += 1
        
        # Calculate confidence score using improved algorithm
        # Use a non-linear scaling that rewards matches more generously
        total_keywords = len(keywords)
        
        if matches == 0:
            confidence = 0.0
        elif matches == 1:
            # Single match: base confidence of 0.6 (60%)
            confidence = 0.6
        elif matches == 2:
            # Two matches: strong indication (75%)
            confidence = 0.75
        elif matches >= 3:
            # Three or more matches: very high confidence
            # Scale from 0.85 for 3 matches to 1.0 for all matches
            base_confidence = 0.85
            if total_keywords > 0:
                # Add bonus for additional matches beyond 3
                additional_matches = matches - 3
                max_additional = max(1, total_keywords - 3)
                bonus = min(0.15, (additional_matches / max_additional) * 0.15)
                confidence = min(1.0, base_confidence + bonus)
            else:
                confidence = base_confidence
        else:
            confidence = 0.0
        
        # Boost confidence for matches in subject line (higher weight)
        if subject_matches > 0:
            # Subject matches are more significant - add 10% per subject match
            confidence = min(1.0, confidence + (subject_matches * 0.1))
        
        # Ensure confidence is within valid range
        confidence = max(0.0, min(1.0, confidence))
        
        details = {
            'matches': matches,
            'total_keywords': total_keywords,
            'matched_keywords': matched_keywords,
            'subject_matches': subject_matches
        }
        
        return confidence, details
    
    def get_category_keywords(self, category: str) -> List[str]:
        """Get keywords for a specific category"""
        if category in self.keyword_patterns:
            return self.keyword_patterns[category]['keywords']
        return []
    
    def add_custom_keywords(self, category: str, keywords: List[str]):
        """Add custom keywords to a category"""
        if category in self.keyword_patterns:
            existing_keywords = self.keyword_patterns[category]['keywords']
            new_keywords = list(set(existing_keywords + keywords))
            
            # Rebuild patterns
            patterns = []
            for keyword in new_keywords:
                pattern = r'\b' + re.escape(keyword.lower()) + r'\b'
                patterns.append(pattern)
            
            self.keyword_patterns[category]['keywords'] = new_keywords
            self.keyword_patterns[category]['patterns'] = patterns
            
            logger.info(f"Added {len(keywords)} keywords to {category}")
        else:
            logger.warning(f"Category {category} not found for keyword addition")
    
    def get_classification_stats(self) -> Dict:
        """Get classification statistics"""
        total_categories = len(self.keyword_patterns)
        total_keywords = sum(len(data['keywords']) for data in self.keyword_patterns.values())
        
        return {
            'total_categories': total_categories,
            'total_keywords': total_keywords,
            'confidence_threshold': self.confidence_threshold,
            'categories': list(self.keyword_patterns.keys())
        }
