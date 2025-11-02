"""
Analytics Engine - BigQuery-powered insights
Handles analytics, ROI calculations, and reporting
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime, timedelta

from services.bigquery_service import BigQueryService

logger = logging.getLogger(__name__)


class AnalyticsEngine:
    """Production analytics engine with BigQuery integration"""
    
    def __init__(self, project_id: str = None, dataset_id: str = "email_analytics"):
        """
        Initialize analytics engine
        
        Args:
            project_id: Google Cloud project ID
            dataset_id: BigQuery dataset ID
        """
        self.bigquery_service = BigQueryService(project_id, dataset_id)
        self.processing_data = []  # Fallback for demo mode
        
        # Initialize BigQuery if available
        if self.bigquery_service.is_available():
            self.bigquery_service.create_dataset_and_tables()
            logger.info("Analytics engine initialized with BigQuery")
        else:
            logger.info("Analytics engine initialized in demo mode")
    
    def log_email_processing(self, processed_email, classification_details: Dict = None) -> None:
        """
        Log email processing data to BigQuery
        
        Args:
            processed_email: ProcessedEmail object
            classification_details: Additional classification details
        """
        if self.bigquery_service.is_available():
            success = self.bigquery_service.log_email_processing(processed_email, classification_details)
            if success:
                logger.info(f"Logged processing data for {processed_email.tracking_number}")
            else:
                logger.warning(f"Failed to log processing data for {processed_email.tracking_number}")
        else:
            # Fallback to demo mode
            self._log_to_demo_data(processed_email)
    
    def _log_to_demo_data(self, processed_email):
        """Fallback logging for demo mode"""
        self.processing_data.append({
            'timestamp': processed_email.date.isoformat(),
            'tracking_number': processed_email.tracking_number,
            'category': processed_email.category,
            'priority': processed_email.priority,
            'confidence': processed_email.confidence,
            'processing_time_ms': processed_email.processing_time_ms
        })
    
    def get_tracking_analytics(self) -> Dict[str, Any]:
        """
        Get analytics specific to tracking numbers
        
        Returns:
            Dict: Tracking analytics data
        """
        if self.bigquery_service.is_available():
            return self._get_bigquery_tracking_analytics()
        else:
            return self._get_demo_tracking_analytics()
    
    def _get_bigquery_tracking_analytics(self) -> Dict[str, Any]:
        """Get tracking analytics from BigQuery"""
        try:
            # Query for tracking number patterns
            query = f"""
            SELECT 
                category,
                COUNT(*) as total_emails,
                AVG(confidence) as avg_confidence,
                AVG(processing_time_ms) as avg_processing_time,
                COUNT(DISTINCT tracking_number) as unique_tracking_numbers
            FROM `{self.bigquery_service.project_id}.{self.bigquery_service.dataset_id}.email_processing`
            WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
            GROUP BY category
            ORDER BY total_emails DESC
            """
            
            results = self.bigquery_service.client.query(query).result()
            
            analytics = {
                'tracking_patterns': [],
                'total_tracking_numbers': 0,
                'category_breakdown': {}
            }
            
            for row in results:
                category_data = {
                    'category': row.category,
                    'total_emails': row.total_emails,
                    'avg_confidence': row.avg_confidence,
                    'avg_processing_time': row.avg_processing_time,
                    'unique_tracking_numbers': row.unique_tracking_numbers
                }
                analytics['tracking_patterns'].append(category_data)
                analytics['category_breakdown'][row.category] = category_data
                analytics['total_tracking_numbers'] += row.unique_tracking_numbers
            
            return analytics
            
        except Exception as e:
            logger.error(f"Failed to get BigQuery tracking analytics: {e}")
            return self._get_demo_tracking_analytics()
    
    def _get_demo_tracking_analytics(self) -> Dict[str, Any]:
        """Get tracking analytics from demo data"""
        if not self.processing_data:
            return {
                'tracking_patterns': [],
                'total_tracking_numbers': 0,
                'category_breakdown': {}
            }
        
        # Analyze demo data
        category_stats = {}
        tracking_numbers = set()
        
        for data in self.processing_data:
            category = data['category']
            tracking_number = data['tracking_number']
            
            if category not in category_stats:
                category_stats[category] = {
                    'total_emails': 0,
                    'total_confidence': 0,
                    'total_processing_time': 0,
                    'tracking_numbers': set()
                }
            
            category_stats[category]['total_emails'] += 1
            category_stats[category]['total_confidence'] += data['confidence']
            category_stats[category]['total_processing_time'] += data['processing_time_ms']
            category_stats[category]['tracking_numbers'].add(tracking_number)
            tracking_numbers.add(tracking_number)
        
        # Convert to analytics format
        analytics = {
            'tracking_patterns': [],
            'total_tracking_numbers': len(tracking_numbers),
            'category_breakdown': {}
        }
        
        for category, stats in category_stats.items():
            pattern = {
                'category': category,
                'total_emails': stats['total_emails'],
                'avg_confidence': stats['total_confidence'] / stats['total_emails'],
                'avg_processing_time': stats['total_processing_time'] / stats['total_emails'],
                'unique_tracking_numbers': len(stats['tracking_numbers'])
            }
            analytics['tracking_patterns'].append(pattern)
            analytics['category_breakdown'][category] = pattern
        
        return analytics
    
    def get_processing_stats(self, days: int = 30) -> Dict[str, Any]:
        """
        Get processing statistics
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Dict: Processing statistics
        """
        if self.bigquery_service.is_available():
            return self.bigquery_service.get_processing_stats(days)
        else:
            return self._get_demo_stats(days)
    
    def _get_demo_stats(self, days: int) -> Dict[str, Any]:
        """Fallback stats for demo mode"""
        from datetime import timezone
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
        
        recent_data = [
            d for d in self.processing_data 
            if datetime.fromisoformat(d['timestamp']).replace(tzinfo=timezone.utc) >= cutoff_date
        ]
        
        if not recent_data:
            return {
                'total_emails': 0,
                'avg_confidence': 0,
                'avg_processing_time': 0,
                'categories': {},
                'priorities': {}
            }
        
        total_emails = len(recent_data)
        avg_confidence = sum(d['confidence'] for d in recent_data) / total_emails
        avg_processing_time = sum(d['processing_time_ms'] for d in recent_data) / total_emails
        
        categories = {}
        priorities = {}
        for data in recent_data:
            category = data['category']
            priority = data['priority']
            categories[category] = categories.get(category, 0) + 1
            priorities[priority] = priorities.get(priority, 0) + 1
        
        return {
            'total_emails': total_emails,
            'avg_confidence': avg_confidence,
            'avg_processing_time': avg_processing_time,
            'categories': categories,
            'priorities': priorities
        }
    
    def calculate_roi(self, emails_processed: int) -> Dict[str, Any]:
        """
        Calculate ROI metrics
        
        Args:
            emails_processed: Number of emails processed
            
        Returns:
            Dict: ROI calculations
        """
        if self.bigquery_service.is_available():
            # Use BigQuery for more accurate ROI calculation
            return self.bigquery_service.calculate_daily_roi()
        else:
            # Fallback to demo calculation
            return self._calculate_demo_roi(emails_processed)
    
    def _calculate_demo_roi(self, emails_processed: int) -> Dict[str, Any]:
        """Demo ROI calculation"""
        HOURS_SAVED_PER_EMAIL = 0.5
        HOURLY_RATE = 25.0
        AI_COST_PER_EMAIL = 0.005
        
        time_saved_hours = emails_processed * HOURS_SAVED_PER_EMAIL
        cost_savings = time_saved_hours * HOURLY_RATE
        ai_costs = emails_processed * AI_COST_PER_EMAIL
        net_savings = cost_savings - ai_costs
        roi_percentage = (net_savings / ai_costs * 100) if ai_costs > 0 else 0
        
        return {
            'emails_processed': emails_processed,
            'time_saved_hours': time_saved_hours,
            'cost_savings': cost_savings,
            'ai_costs': ai_costs,
            'net_savings': net_savings,
            'roi_percentage': roi_percentage,
            'efficiency_gain': f"{time_saved_hours:.1f} hours saved"
        }
    
    def get_category_insights(self, days: int = 30) -> Dict[str, Any]:
        """
        Get category-specific insights
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Dict: Category insights
        """
        if self.bigquery_service.is_available():
            return self.bigquery_service.get_category_insights(days)
        else:
            return self._get_demo_category_insights(days)
    
    def _get_demo_category_insights(self, days: int) -> Dict[str, Any]:
        """Demo category insights"""
        stats = self.get_processing_stats(days)
        categories = stats.get('categories', {})
        
        if not categories:
            return {'insights': 'No data available'}
        
        most_common = max(categories.items(), key=lambda x: x[1])
        total = sum(categories.values())
        distribution = {
            category: (count / total * 100) 
            for category, count in categories.items()
        }
        
        return {
            'most_common_category': most_common[0],
            'most_common_count': most_common[1],
            'distribution': distribution,
            'total_categories': len(categories)
        }
    
    def get_performance_metrics(self, days: int = 30) -> Dict[str, Any]:
        """
        Get performance metrics
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Dict: Performance metrics
        """
        if self.bigquery_service.is_available():
            return self.bigquery_service.get_performance_metrics(days)
        else:
            return self._get_demo_performance_metrics(days)
    
    def _get_demo_performance_metrics(self, days: int) -> Dict[str, Any]:
        """Demo performance metrics"""
        stats = self.get_processing_stats(days)
        
        return {
            'avg_processing_time_ms': stats.get('avg_processing_time', 0),
            'avg_confidence': stats.get('avg_confidence', 0),
            'total_emails': stats.get('total_emails', 0),
            'processing_efficiency': 'High' if stats.get('avg_processing_time', 0) < 1000 else 'Medium'
        }
    
    def test_connection(self) -> bool:
        """Test analytics connection"""
        if self.bigquery_service.is_available():
            return self.bigquery_service.test_connection()
        else:
            logger.info("Analytics running in demo mode")
            return True


class DemoAnalytics:
    """Demo analytics engine (simplified version)"""
    
    def __init__(self, gcs_client=None):
        """
        Initialize analytics engine
        
        Args:
            gcs_client: Google Cloud Storage client (optional for demo)
        """
        self.gcs = gcs_client
        self.processing_data = []
        
        logger.info("Analytics engine initialized")
    
    def log_email_processing(self, processed_email) -> None:
        """
        Log email processing data
        
        Args:
            processed_email: ProcessedEmail object
        """
        data = {
            'timestamp': datetime.now(),
            'message_id': processed_email.message_id,
            'category': processed_email.category,
            'priority': processed_email.priority,
            'confidence': processed_email.confidence,
            'tracking_number': processed_email.tracking_number,
            'processing_time_ms': processed_email.processing_time_ms,
            'sender': processed_email.sender,
            'subject': processed_email.subject[:100],  # Truncate for storage
            'response_due': processed_email.response_due
        }
        
        self.processing_data.append(data)
        logger.info(f"Logged processing data for {processed_email.tracking_number}")
    
    def get_processing_stats(self, days: int = 30) -> Dict[str, Any]:
        """
        Get processing statistics
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Dict: Processing statistics
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        
        # Filter data by date
        recent_data = [
            d for d in self.processing_data 
            if d['timestamp'] >= cutoff_date
        ]
        
        if not recent_data:
            return {
                'total_emails': 0,
                'avg_confidence': 0,
                'avg_processing_time': 0,
                'categories': {},
                'priorities': {}
            }
        
        # Calculate statistics
        total_emails = len(recent_data)
        avg_confidence = sum(d['confidence'] for d in recent_data) / total_emails
        avg_processing_time = sum(d['processing_time_ms'] for d in recent_data) / total_emails
        
        # Category distribution
        categories = {}
        for data in recent_data:
            category = data['category']
            categories[category] = categories.get(category, 0) + 1
        
        # Priority distribution
        priorities = {}
        for data in recent_data:
            priority = data['priority']
            priorities[priority] = priorities.get(priority, 0) + 1
        
        return {
            'total_emails': total_emails,
            'avg_confidence': avg_confidence,
            'avg_processing_time': avg_processing_time,
            'categories': categories,
            'priorities': priorities
        }
    
    def calculate_roi(self, emails_processed: int) -> Dict[str, Any]:
        """
        Calculate ROI metrics
        
        Args:
            emails_processed: Number of emails processed
            
        Returns:
            Dict: ROI calculations
        """
        # Constants for ROI calculation
        HOURS_SAVED_PER_EMAIL = 0.5  # 30 minutes per email
        HOURLY_RATE = 25.0  # $25/hour
        AI_COST_PER_EMAIL = 0.005  # $0.005 per email
        
        # Calculate savings
        time_saved_hours = emails_processed * HOURS_SAVED_PER_EMAIL
        cost_savings = time_saved_hours * HOURLY_RATE
        ai_costs = emails_processed * AI_COST_PER_EMAIL
        net_savings = cost_savings - ai_costs
        
        # Calculate ROI
        roi_percentage = (net_savings / ai_costs * 100) if ai_costs > 0 else 0
        efficiency_gain = f"{time_saved_hours:.1f} hours saved"
        
        return {
            'emails_processed': emails_processed,
            'time_saved_hours': time_saved_hours,
            'cost_savings': cost_savings,
            'ai_costs': ai_costs,
            'net_savings': net_savings,
            'roi_percentage': roi_percentage,
            'efficiency_gain': efficiency_gain
        }
    
    def get_category_insights(self, days: int = 30) -> Dict[str, Any]:
        """
        Get category-specific insights
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Dict: Category insights
        """
        stats = self.get_processing_stats(days)
        categories = stats.get('categories', {})
        
        if not categories:
            return {'insights': 'No data available'}
        
        # Find most common category
        most_common = max(categories.items(), key=lambda x: x[1])
        
        # Calculate distribution percentages
        total = sum(categories.values())
        distribution = {
            category: (count / total * 100) 
            for category, count in categories.items()
        }
        
        return {
            'most_common_category': most_common[0],
            'most_common_count': most_common[1],
            'distribution': distribution,
            'total_categories': len(categories)
        }
    
    def get_performance_metrics(self, days: int = 30) -> Dict[str, Any]:
        """
        Get performance metrics
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Dict: Performance metrics
        """
        stats = self.get_processing_stats(days)
        
        return {
            'avg_processing_time_ms': stats.get('avg_processing_time', 0),
            'avg_confidence': stats.get('avg_confidence', 0),
            'total_emails': stats.get('total_emails', 0),
            'processing_efficiency': 'High' if stats.get('avg_processing_time', 0) < 1000 else 'Medium'
        }
