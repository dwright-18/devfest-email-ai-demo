"""
BigQuery Service - Analytics Data Storage and Retrieval
Handles BigQuery operations for email analytics and insights
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import json

try:
    from google.cloud import bigquery
    from google.cloud.exceptions import NotFound
    BIGQUERY_AVAILABLE = True
except ImportError:
    BIGQUERY_AVAILABLE = False
    bigquery = None

from config import EMAIL_CATEGORIES

logger = logging.getLogger(__name__)


class BigQueryService:
    """BigQuery service for analytics data storage and retrieval"""
    
    def __init__(self, project_id: str = None, dataset_id: str = "email_analytics"):
        """
        Initialize BigQuery service
        
        Args:
            project_id: Google Cloud project ID
            dataset_id: BigQuery dataset ID
        """
        self.project_id = project_id
        self.dataset_id = dataset_id
        self.client = None
        self.dataset = None
        
        if not BIGQUERY_AVAILABLE:
            logger.warning("BigQuery not available - using demo mode")
            return
        
        try:
            import os
            from pathlib import Path
            
            # Get project ID from parameter or environment
            final_project_id = project_id or os.getenv('GOOGLE_CLOUD_PROJECT')
            
            if not final_project_id:
                logger.error("No project ID provided and GOOGLE_CLOUD_PROJECT not set")
                logger.error("Please provide project_id or set GOOGLE_CLOUD_PROJECT environment variable")
                self.client = None
                return
            
            # Solution: Use gcloud CLI's Application Default Credentials (ADC)
            # The auth library checks credentials.json BEFORE ADC, so we need to explicitly
            # set GOOGLE_APPLICATION_CREDENTIALS to point to the ADC file.
            #
            # This bypasses credentials.json completely while using gcloud's ADC.
            
            # Set GOOGLE_APPLICATION_CREDENTIALS to gcloud ADC if not already set
            # This bypasses credentials.json completely
            if not os.getenv('GOOGLE_APPLICATION_CREDENTIALS'):
                # Locate gcloud's ADC file
                # On Windows: %APPDATA%\gcloud\application_default_credentials.json
                try:
                    from google.auth import _cloud_sdk
                    adc_path = _cloud_sdk.get_application_default_credentials_path()
                    if adc_path and Path(adc_path).exists():
                        # Set environment variable to bypass credentials.json
                        os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = str(adc_path)
                        logger.info(f"✅ Using gcloud Application Default Credentials from: {adc_path}")
                    else:
                        logger.warning("⚠️  gcloud ADC file not found. Run: gcloud auth application-default login")
                except Exception as adc_error:
                    logger.warning(f"⚠️  Could not locate gcloud ADC: {adc_error}")
                    logger.warning("💡 Set GOOGLE_APPLICATION_CREDENTIALS manually or run: gcloud auth application-default login")
            
            # Create BigQuery client - will use GOOGLE_APPLICATION_CREDENTIALS if set
            # which points to gcloud's ADC, bypassing credentials.json
            self.client = bigquery.Client(project=final_project_id)
            self.dataset = self.client.dataset(dataset_id)
            logger.info(f"BigQuery service initialized for project {final_project_id}")
            self.project_id = final_project_id
                    
        except Exception as e:
            logger.error(f"BigQuery initialization failed: {e}")
            logger.error("\nTroubleshooting:")
            logger.error("1. Run: gcloud auth application-default login")
            logger.error("2. Or set GOOGLE_APPLICATION_CREDENTIALS environment variable")
            logger.error(f"3. Verify project ID is correct: {final_project_id if 'final_project_id' in locals() else project_id}")
            self.client = None
    
    def is_available(self) -> bool:
        """Check if BigQuery is available"""
        return self.client is not None and BIGQUERY_AVAILABLE
    
    def create_dataset_and_tables(self) -> bool:
        """
        Create BigQuery dataset and tables if they don't exist
        
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.is_available():
            logger.warning("BigQuery not available - skipping table creation")
            return False
        
        try:
            # Create dataset
            dataset_ref = self.client.dataset(self.dataset_id)
            try:
                self.client.get_dataset(dataset_ref)
                logger.info(f"Dataset {self.dataset_id} already exists")
            except NotFound:
                dataset = bigquery.Dataset(dataset_ref)
                dataset.location = "US"
                dataset.description = "Email AI Analytics Dataset"
                self.client.create_dataset(dataset)
                logger.info(f"Created dataset {self.dataset_id}")
            
            # Create tables
            self._create_email_processing_table()
            self._create_category_analytics_table()
            self._create_performance_metrics_table()
            self._create_roi_analytics_table()
            
            logger.info("BigQuery dataset and tables created successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create BigQuery tables: {e}")
            return False
    
    def _create_email_processing_table(self):
        """Create email_processing table"""
        table_id = f"{self.project_id}.{self.dataset_id}.email_processing"
        
        schema = [
            bigquery.SchemaField("timestamp", "TIMESTAMP", mode="REQUIRED"),
            bigquery.SchemaField("message_id", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("thread_id", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("sender", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("subject", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("category", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("priority", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("confidence", "FLOAT", mode="REQUIRED"),
            bigquery.SchemaField("tracking_number", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("processing_time_ms", "INTEGER", mode="REQUIRED"),
            bigquery.SchemaField("response_due", "TIMESTAMP", mode="REQUIRED"),
            bigquery.SchemaField("actions_taken", "STRING", mode="REPEATED"),
            bigquery.SchemaField("classification_method", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("ai_model", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("keywords_matched", "STRING", mode="REPEATED"),
        ]
        
        table = bigquery.Table(table_id, schema=schema)
        table.time_partitioning = bigquery.TimePartitioning(
            type_=bigquery.TimePartitioningType.DAY,
            field="timestamp"
        )
        
        try:
            self.client.create_table(table)
            logger.info(f"Created table {table_id}")
        except Exception as e:
            if "already exists" in str(e).lower():
                logger.info(f"Table {table_id} already exists")
            else:
                raise
    
    def _create_category_analytics_table(self):
        """Create category_analytics table"""
        table_id = f"{self.project_id}.{self.dataset_id}.category_analytics"
        
        schema = [
            bigquery.SchemaField("date", "DATE", mode="REQUIRED"),
            bigquery.SchemaField("category", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("count", "INTEGER", mode="REQUIRED"),
            bigquery.SchemaField("avg_confidence", "FLOAT", mode="REQUIRED"),
            bigquery.SchemaField("avg_processing_time_ms", "FLOAT", mode="REQUIRED"),
            bigquery.SchemaField("priority_distribution", "STRING", mode="REQUIRED"),
        ]
        
        table = bigquery.Table(table_id, schema=schema)
        
        try:
            self.client.create_table(table)
            logger.info(f"Created table {table_id}")
        except Exception as e:
            if "already exists" in str(e).lower():
                logger.info(f"Table {table_id} already exists")
            else:
                raise
    
    def _create_performance_metrics_table(self):
        """Create performance_metrics table"""
        table_id = f"{self.project_id}.{self.dataset_id}.performance_metrics"
        
        schema = [
            bigquery.SchemaField("timestamp", "TIMESTAMP", mode="REQUIRED"),
            bigquery.SchemaField("metric_name", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("metric_value", "FLOAT", mode="REQUIRED"),
            bigquery.SchemaField("metric_unit", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("tags", "STRING", mode="REPEATED"),
        ]
        
        table = bigquery.Table(table_id, schema=schema)
        
        try:
            self.client.create_table(table)
            logger.info(f"Created table {table_id}")
        except Exception as e:
            if "already exists" in str(e).lower():
                logger.info(f"Table {table_id} already exists")
            else:
                raise
    
    def _create_roi_analytics_table(self):
        """Create roi_analytics table"""
        table_id = f"{self.project_id}.{self.dataset_id}.roi_analytics"
        
        schema = [
            bigquery.SchemaField("date", "DATE", mode="REQUIRED"),
            bigquery.SchemaField("emails_processed", "INTEGER", mode="REQUIRED"),
            bigquery.SchemaField("time_saved_hours", "FLOAT", mode="REQUIRED"),
            bigquery.SchemaField("cost_savings", "FLOAT", mode="REQUIRED"),
            bigquery.SchemaField("ai_costs", "FLOAT", mode="REQUIRED"),
            bigquery.SchemaField("net_savings", "FLOAT", mode="REQUIRED"),
            bigquery.SchemaField("roi_percentage", "FLOAT", mode="REQUIRED"),
        ]
        
        table = bigquery.Table(table_id, schema=schema)
        
        try:
            self.client.create_table(table)
            logger.info(f"Created table {table_id}")
        except Exception as e:
            if "already exists" in str(e).lower():
                logger.info(f"Table {table_id} already exists")
            else:
                raise
    
    def log_email_processing(self, processed_email, classification_details: Dict = None) -> bool:
        """
        Log email processing data to BigQuery
        
        Args:
            processed_email: ProcessedEmail object
            classification_details: Additional classification details
            
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.is_available():
            logger.warning(f"BigQuery not available - skipping data logging for {processed_email.tracking_number}")
            return False
        
        try:
            # Prepare data for insertion
            row_data = {
                "timestamp": processed_email.date.isoformat(),
                "message_id": processed_email.message_id,
                "thread_id": processed_email.email_data.thread_id,
                "sender": processed_email.sender,
                "subject": processed_email.subject[:500],  # Truncate for storage
                "category": processed_email.category,
                "priority": processed_email.priority,
                "confidence": processed_email.confidence,
                "tracking_number": processed_email.tracking_number,
                "processing_time_ms": processed_email.processing_time_ms,
                "response_due": processed_email.response_due.isoformat(),
                "actions_taken": processed_email.actions_taken,
                "classification_method": classification_details.get('method', 'unknown') if classification_details else 'unknown',
                "ai_model": classification_details.get('ai_model') if classification_details else None,
                "keywords_matched": classification_details.get('matched_keywords', []) if classification_details else [],
            }
            
            # Insert data
            table_id = f"{self.project_id}.{self.dataset_id}.email_processing"
            logger.info(f"Inserting data into BigQuery table: {table_id}")
            logger.debug(f"Row data: tracking_number={processed_email.tracking_number}, category={processed_email.category}")
            
            table = self.client.get_table(table_id)
            
            errors = self.client.insert_rows_json(table, [row_data])
            if errors:
                logger.error(f"BigQuery insert errors for {processed_email.tracking_number}: {errors}")
                logger.error(f"  Table: {table_id}")
                logger.error(f"  Row data keys: {list(row_data.keys())}")
                return False
            
            logger.info(f"✅ Successfully logged email processing data to BigQuery: {processed_email.tracking_number}")
            logger.info(f"   Table: {table_id}")
            logger.info(f"   Category: {processed_email.category}, Priority: {processed_email.priority}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to log email processing data for {processed_email.tracking_number}: {e}")
            logger.error(f"   Error type: {type(e).__name__}")
            import traceback
            logger.debug(traceback.format_exc())
            return False
    
    def get_processing_stats(self, days: int = 30) -> Dict[str, Any]:
        """
        Get email processing statistics from BigQuery
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Dict: Processing statistics
        """
        if not self.is_available():
            logger.warning("BigQuery not available - returning empty stats")
            return {
                'total_emails': 0,
                'avg_confidence': 0,
                'avg_processing_time': 0,
                'categories': {},
                'priorities': {}
            }
        
        try:
            query = f"""
            SELECT 
                COUNT(*) as total_emails,
                AVG(confidence) as avg_confidence,
                AVG(processing_time_ms) as avg_processing_time,
                category,
                priority,
                COUNT(*) as count
            FROM `{self.project_id}.{self.dataset_id}.email_processing`
            WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL {days} DAY)
            GROUP BY category, priority
            """
            
            query_job = self.client.query(query)
            results = query_job.result()
            
            # Process results
            total_emails = 0
            total_confidence = 0
            total_processing_time = 0
            categories = {}
            priorities = {}
            
            for row in results:
                total_emails += row.count
                total_confidence += row.avg_confidence * row.count
                total_processing_time += row.avg_processing_time * row.count
                
                categories[row.category] = categories.get(row.category, 0) + row.count
                priorities[row.priority] = priorities.get(row.priority, 0) + row.count
            
            return {
                'total_emails': total_emails,
                'avg_confidence': total_confidence / total_emails if total_emails > 0 else 0,
                'avg_processing_time': total_processing_time / total_emails if total_emails > 0 else 0,
                'categories': categories,
                'priorities': priorities
            }
            
        except Exception as e:
            logger.error(f"Failed to get processing stats: {e}")
            return {
                'total_emails': 0,
                'avg_confidence': 0,
                'avg_processing_time': 0,
                'categories': {},
                'priorities': {}
            }
    
    def get_category_insights(self, days: int = 30) -> Dict[str, Any]:
        """
        Get category-specific insights from BigQuery
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Dict: Category insights
        """
        if not self.is_available():
            return {'insights': 'BigQuery not available'}
        
        try:
            query = f"""
            SELECT 
                category,
                COUNT(*) as count,
                AVG(confidence) as avg_confidence,
                AVG(processing_time_ms) as avg_processing_time
            FROM `{self.project_id}.{self.dataset_id}.email_processing`
            WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL {days} DAY)
            GROUP BY category
            ORDER BY count DESC
            """
            
            query_job = self.client.query(query)
            results = query_job.result()
            
            category_data = {}
            total_emails = 0
            
            for row in results:
                category_data[row.category] = {
                    'count': row.count,
                    'avg_confidence': row.avg_confidence,
                    'avg_processing_time': row.avg_processing_time
                }
                total_emails += row.count
            
            # Calculate distribution
            distribution = {}
            for category, data in category_data.items():
                distribution[category] = (data['count'] / total_emails * 100) if total_emails > 0 else 0
            
            # Find most common category
            most_common = max(category_data.items(), key=lambda x: x[1]['count']) if category_data else (None, None)
            
            return {
                'category_data': category_data,
                'distribution': distribution,
                'most_common_category': most_common[0] if most_common[0] else 'None',
                'most_common_count': most_common[1]['count'] if most_common[1] else 0,
                'total_categories': len(category_data)
            }
            
        except Exception as e:
            logger.error(f"Failed to get category insights: {e}")
            return {'insights': f'Error: {e}'}
    
    def calculate_daily_roi(self, date: datetime = None) -> Dict[str, Any]:
        """
        Calculate daily ROI metrics
        
        Args:
            date: Date to calculate ROI for (defaults to today)
            
        Returns:
            Dict: ROI calculations
        """
        if not self.is_available():
            return {
                'emails_processed': 0,
                'time_saved_hours': 0,
                'cost_savings': 0,
                'ai_costs': 0,
                'net_savings': 0,
                'roi_percentage': 0
            }
        
        if date is None:
            date = datetime.now().date()
        
        try:
            query = f"""
            SELECT 
                COUNT(*) as emails_processed,
                AVG(processing_time_ms) as avg_processing_time
            FROM `{self.project_id}.{self.dataset_id}.email_processing`
            WHERE DATE(timestamp) = '{date}'
            """
            
            query_job = self.client.query(query)
            results = list(query_job.result())
            
            if not results:
                return {
                    'emails_processed': 0,
                    'time_saved_hours': 0,
                    'cost_savings': 0,
                    'ai_costs': 0,
                    'net_savings': 0,
                    'roi_percentage': 0
                }
            
            row = results[0]
            emails_processed = row.emails_processed or 0
            
            # ROI calculation constants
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
                'roi_percentage': roi_percentage
            }
            
        except Exception as e:
            logger.error(f"Failed to calculate ROI: {e}")
            return {
                'emails_processed': 0,
                'time_saved_hours': 0,
                'cost_savings': 0,
                'ai_costs': 0,
                'net_savings': 0,
                'roi_percentage': 0
            }
    
    def get_performance_metrics(self, days: int = 7) -> Dict[str, Any]:
        """
        Get system performance metrics
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Dict: Performance metrics
        """
        if not self.is_available():
            return {
                'avg_processing_time_ms': 0,
                'avg_confidence': 0,
                'total_emails': 0,
                'processing_efficiency': 'Unknown'
            }
        
        try:
            query = f"""
            SELECT 
                AVG(processing_time_ms) as avg_processing_time,
                AVG(confidence) as avg_confidence,
                COUNT(*) as total_emails,
                COUNT(DISTINCT DATE(timestamp)) as active_days
            FROM `{self.project_id}.{self.dataset_id}.email_processing`
            WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL {days} DAY)
            """
            
            query_job = self.client.query(query)
            results = list(query_job.result())
            
            if not results:
                return {
                    'avg_processing_time_ms': 0,
                    'avg_confidence': 0,
                    'total_emails': 0,
                    'processing_efficiency': 'No Data'
                }
            
            row = results[0]
            avg_processing_time = row.avg_processing_time or 0
            avg_confidence = row.avg_confidence or 0
            total_emails = row.total_emails or 0
            
            # Determine efficiency level
            if avg_processing_time < 1000:
                efficiency = 'High'
            elif avg_processing_time < 2000:
                efficiency = 'Medium'
            else:
                efficiency = 'Low'
            
            return {
                'avg_processing_time_ms': avg_processing_time,
                'avg_confidence': avg_confidence,
                'total_emails': total_emails,
                'processing_efficiency': efficiency,
                'active_days': row.active_days or 0
            }
            
        except Exception as e:
            logger.error(f"Failed to get performance metrics: {e}")
            return {
                'avg_processing_time_ms': 0,
                'avg_confidence': 0,
                'total_emails': 0,
                'processing_efficiency': 'Error'
            }
    
    def test_connection(self) -> bool:
        """
        Test BigQuery connection
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        if not self.is_available():
            logger.warning("BigQuery not available")
            return False
        
        try:
            # Test connection by listing datasets
            datasets = list(self.client.list_datasets())
            logger.info(f"BigQuery connection successful. Found {len(datasets)} datasets")
            return True
        except Exception as e:
            logger.error(f"BigQuery connection test failed: {e}")
            return False
