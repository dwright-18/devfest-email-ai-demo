"""
Tracking Service - Enhanced tracking number generation and management
Handles unique tracking number generation with persistence and validation
"""

import json
import logging
import os
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from pathlib import Path

logger = logging.getLogger(__name__)


class TrackingService:
    """Enhanced tracking number generation service"""
    
    def __init__(self, data_dir: str = "data", project_id: str = None):
        """
        Initialize tracking service
        
        Args:
            data_dir: Directory to store tracking data
            project_id: Google Cloud project ID for BigQuery integration
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.project_id = project_id
        
        # Tracking data file
        self.tracking_file = self.data_dir / "tracking_data.json"
        
        # Load existing tracking data
        self.tracking_data = self._load_tracking_data()
        
        # Initialize counters if not exist
        if 'counters' not in self.tracking_data:
            self.tracking_data['counters'] = {}
        if 'generated_numbers' not in self.tracking_data:
            self.tracking_data['generated_numbers'] = set()
        if 'metadata' not in self.tracking_data:
            self.tracking_data['metadata'] = {
                'created_at': datetime.now().isoformat(),
                'last_updated': datetime.now().isoformat(),
                'total_generated': 0
            }
        
        logger.info("Tracking service initialized")
    
    def _load_tracking_data(self) -> Dict:
        """Load tracking data from file"""
        if self.tracking_file.exists():
            try:
                with open(self.tracking_file, 'r') as f:
                    data = json.load(f)
                    # Convert set from list (JSON doesn't support sets)
                    if 'generated_numbers' in data:
                        data['generated_numbers'] = set(data['generated_numbers'])
                    return data
            except Exception as e:
                logger.warning(f"Failed to load tracking data: {e}")
        
        return {}
    
    def _save_tracking_data(self) -> bool:
        """Save tracking data to file"""
        try:
            # Convert set to list for JSON serialization
            data_to_save = self.tracking_data.copy()
            data_to_save['generated_numbers'] = list(data_to_save['generated_numbers'])
            data_to_save['metadata']['last_updated'] = datetime.now().isoformat()
            
            with open(self.tracking_file, 'w') as f:
                json.dump(data_to_save, f, indent=2)
            return True
        except Exception as e:
            logger.error(f"Failed to save tracking data: {e}")
            return False
    
    def generate_tracking_number(self, category: str, prefix: str = None) -> str:
        """
        Generate a unique tracking number for a category
        
        Args:
            category: Email category
            prefix: Optional custom prefix (uses category default if not provided)
            
        Returns:
            str: Unique tracking number
        """
        # Use provided prefix or get from category config
        if not prefix:
            from config import EMAIL_CATEGORIES
            prefix = EMAIL_CATEGORIES.get(category, {}).get('tracking_prefix', 'GEN')
        
        # Ensure category counter exists
        if category not in self.tracking_data['counters']:
            self.tracking_data['counters'][category] = 0
        
        # Generate unique tracking number
        max_attempts = 1000
        for attempt in range(max_attempts):
            # Increment counter
            self.tracking_data['counters'][category] += 1
            counter = self.tracking_data['counters'][category]
            
            # Generate tracking number
            tracking_number = f"{prefix}-{counter:04d}"
            
            # Check for uniqueness
            if tracking_number not in self.tracking_data['generated_numbers']:
                # Add to generated numbers set
                self.tracking_data['generated_numbers'].add(tracking_number)
                
                # Update metadata
                self.tracking_data['metadata']['total_generated'] += 1
                
                # Save data
                self._save_tracking_data()
                
                logger.info(f"Generated tracking number: {tracking_number} for category: {category}")
                return tracking_number
        
        # Fallback with UUID if uniqueness can't be guaranteed
        fallback_number = f"{prefix}-{uuid.uuid4().hex[:8].upper()}"
        self.tracking_data['generated_numbers'].add(fallback_number)
        self.tracking_data['metadata']['total_generated'] += 1
        self._save_tracking_data()
        
        logger.warning(f"Used fallback tracking number: {fallback_number}")
        return fallback_number
    
    def generate_enhanced_tracking_number(self, category: str, email_data=None) -> str:
        """
        Generate enhanced tracking number with additional metadata
        
        Args:
            category: Email category
            email_data: Optional email data for enhanced tracking
            
        Returns:
            str: Enhanced tracking number
        """
        # Get base tracking number
        base_number = self.generate_tracking_number(category)
        
        # Add timestamp component for better uniqueness
        timestamp = datetime.now().strftime("%y%m%d")
        
        # Add category-specific enhancements
        enhanced_number = f"{base_number}-{timestamp}"
        
        # If email data provided, add sender hash for correlation
        if email_data and hasattr(email_data, 'sender'):
            sender_hash = str(hash(email_data.sender))[-4:].upper()
            enhanced_number = f"{enhanced_number}-{sender_hash}"
        
        return enhanced_number
    
    def validate_tracking_number(self, tracking_number: str) -> Tuple[bool, str]:
        """
        Validate tracking number format and uniqueness
        
        Args:
            tracking_number: Tracking number to validate
            
        Returns:
            Tuple[bool, str]: (is_valid, error_message)
        """
        if not tracking_number:
            return False, "Tracking number cannot be empty"
        
        # Check format: PREFIX-NUMBER or PREFIX-NUMBER-TIMESTAMP-HASH
        parts = tracking_number.split('-')
        if len(parts) < 2:
            return False, "Invalid format: must contain at least PREFIX-NUMBER"
        
        # Check if already exists
        if tracking_number in self.tracking_data['generated_numbers']:
            return True, "Valid and unique"
        
        # Check if it's a valid format
        try:
            prefix = parts[0]
            number = int(parts[1])
            if number < 1:
                return False, "Number must be positive"
        except ValueError:
            return False, "Number part must be numeric"
        
        return True, "Valid format"
    
    def get_tracking_stats(self) -> Dict:
        """Get tracking statistics"""
        stats = {
            'total_generated': self.tracking_data['metadata']['total_generated'],
            'by_category': {},
            'recent_activity': [],
            'data_file_size': 0
        }
        
        # Category breakdown
        for category, count in self.tracking_data['counters'].items():
            stats['by_category'][category] = count
        
        # File size
        if self.tracking_file.exists():
            stats['data_file_size'] = self.tracking_file.stat().st_size
        
        return stats
    
    def search_tracking_numbers(self, query: str = None, category: str = None) -> List[str]:
        """
        Search for tracking numbers
        
        Args:
            query: Search query
            category: Filter by category
            
        Returns:
            List[str]: Matching tracking numbers
        """
        results = []
        
        # Get category prefix mapping
        from config import EMAIL_CATEGORIES
        
        for tracking_number in self.tracking_data['generated_numbers']:
            # Filter by category if specified
            if category:
                # Get the prefix for this category
                category_prefix = EMAIL_CATEGORIES.get(category, {}).get('tracking_prefix', '')
                if not tracking_number.startswith(f"{category_prefix}-"):
                    continue
            
            # Filter by query if specified
            if query and query.lower() not in tracking_number.lower():
                continue
            
            results.append(tracking_number)
        
        return sorted(results)
    
    def cleanup_old_data(self, days_to_keep: int = 365) -> int:
        """
        Clean up old tracking data
        
        Args:
            days_to_keep: Number of days to keep data
            
        Returns:
            int: Number of records cleaned up
        """
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)
        cleaned_count = 0
        
        # This is a simplified cleanup - in production, you'd want more sophisticated logic
        # For now, we'll just reset counters if they get too high
        max_counter = 9999
        for category in self.tracking_data['counters']:
            if self.tracking_data['counters'][category] > max_counter:
                self.tracking_data['counters'][category] = 0
                cleaned_count += 1
        
        if cleaned_count > 0:
            self._save_tracking_data()
        
        return cleaned_count
    
    def export_tracking_data(self, output_file: str = None) -> str:
        """
        Export tracking data to file
        
        Args:
            output_file: Output file path
            
        Returns:
            str: Path to exported file
        """
        if not output_file:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = self.data_dir / f"tracking_export_{timestamp}.json"
        
        try:
            with open(output_file, 'w') as f:
                json.dump(self.tracking_data, f, indent=2, default=str)
            
            logger.info(f"Tracking data exported to: {output_file}")
            return str(output_file)
        except Exception as e:
            logger.error(f"Failed to export tracking data: {e}")
            raise
    
    def import_tracking_data(self, import_file: str) -> bool:
        """
        Import tracking data from file
        
        Args:
            import_file: Path to import file
            
        Returns:
            bool: True if successful
        """
        try:
            with open(import_file, 'r') as f:
                imported_data = json.load(f)
            
            # Merge with existing data
            if 'counters' in imported_data:
                for category, count in imported_data['counters'].items():
                    self.tracking_data['counters'][category] = max(
                        self.tracking_data['counters'].get(category, 0),
                        count
                    )
            
            if 'generated_numbers' in imported_data:
                self.tracking_data['generated_numbers'].update(imported_data['generated_numbers'])
            
            self._save_tracking_data()
            logger.info(f"Tracking data imported from: {import_file}")
            return True
        except Exception as e:
            logger.error(f"Failed to import tracking data: {e}")
            return False
