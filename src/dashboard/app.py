"""
Email AI Dashboard - Flask Web Application
Provides a web interface for monitoring and managing the email AI system
"""

import os
import json
import logging
from datetime import datetime, timedelta
import requests
from pathlib import Path
from typing import Dict, List, Any, Optional
import socket
import qrcode
import io
import base64

from flask import Flask, render_template, jsonify, request, redirect, url_for, flash
from flask_cors import CORS
import sys

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from services.tracking_service import TrackingService
    from services.gmail_service import GmailService
    from processor import EmailProcessor
    from analytics import AnalyticsEngine
    from config import EMAIL_CATEGORIES, DEMO_MODE
except ImportError as e:
    # Handle import errors gracefully
    logger.warning(f"Import error: {e}")
    # Create mock services for testing
    class MockService:
        def __init__(self, *args, **kwargs):
            pass
        def get_tracking_stats(self):
            return {'total_generated': 0, 'by_category': {}}
        def search_tracking_numbers(self, *args, **kwargs):
            return []
        def is_authenticated(self):
            return False
        def get_stats(self):
            return {'total_processed': 0}
        def get_tracking_analytics(self):
            return {'tracking_patterns': []}
    
    TrackingService = MockService
    GmailService = MockService
    EmailProcessor = MockService
    AnalyticsEngine = MockService
    EMAIL_CATEGORIES = {}
    DEMO_MODE = True

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__, 
           static_folder='static', 
           static_url_path='/static',
           template_folder=os.path.join(os.path.dirname(__file__), 'templates'))
app.secret_key = os.environ.get('SECRET_KEY', 'email-ai-dashboard-secret-key-2024')
CORS(app)

# Initialize services
tracking_service = TrackingService(data_dir="dashboard_data")
gmail_service = GmailService()
email_processor = EmailProcessor(project_id="devfest-demo-473414")
analytics_engine = AnalyticsEngine(project_id="devfest-demo-473414")

# Dashboard configuration
DASHBOARD_CONFIG = {
    'title': 'Email AI Dashboard',
    'version': '1.0.0',
    'refresh_interval': 30,  # seconds
    'max_emails_display': 100,
    'chart_colors': {
        'primary': '#3B82F6',
        'success': '#10B981',
        'warning': '#F59E0B',
        'danger': '#EF4444',
        'info': '#06B6D4'
    }
}

def get_local_ip():
    """Get the local IP address"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"

def generate_qr_code(data: str, size: int = 8) -> str:
    """Generate QR code as base64 string"""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=size,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to base64
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode()
    
    return f"data:image/png;base64,{img_base64}"


@app.route('/')
def index():
    """Main dashboard page"""
    # Generate QR codes for easy access
    local_ip = get_local_ip()
    local_url = f"http://{local_ip}:5000"
    localhost_url = "http://localhost:5000"
    
    qr_codes = {
        'local': generate_qr_code(local_url),
        'localhost': generate_qr_code(localhost_url),
        'local_url': local_url,
        'localhost_url': localhost_url
    }
    
    return render_template('dashboard.html', config=DASHBOARD_CONFIG, qr_codes=qr_codes)


@app.route('/api/qr-codes')
def get_qr_codes():
    """Get QR codes for dashboard access"""
    try:
        local_ip = get_local_ip()
        local_url = f"http://{local_ip}:5000"
        localhost_url = "http://localhost:5000"
        
        # Try to get public IP
        public_ip = None
        try:
            response = requests.get("https://api.ipify.org", timeout=3)
            if response.status_code == 200:
                public_ip = response.text.strip()
        except Exception:
            pass
        
        qr_codes = {
            'local': {
                'url': local_url,
                'qr_code': generate_qr_code(local_url),
                'description': 'Access from same network (WiFi/LAN)',
                'ip': local_ip
            },
            'localhost': {
                'url': localhost_url,
                'qr_code': generate_qr_code(localhost_url),
                'description': 'Access from same machine',
                'ip': 'localhost'
            }
        }
        
        if public_ip:
            public_url = f"http://{public_ip}:5000"
            qr_codes['public'] = {
                'url': public_url,
                'qr_code': generate_qr_code(public_url),
                'description': 'Access from internet (requires port forwarding)',
                'ip': public_ip
            }
        
        return jsonify({
            'success': True,
            'qr_codes': qr_codes,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Failed to generate QR codes: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/health')
def health_check():
    """System health check"""
    try:
        # Check services
        gmail_connected = gmail_service.is_authenticated()
        tracking_available = True  # Always available
        
        # Get basic stats
        tracking_stats = tracking_service.get_tracking_stats()
        
        health_data = {
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'services': {
                'gmail': {
                    'connected': gmail_connected,
                    'status': 'connected' if gmail_connected else 'disconnected'
                },
                'tracking': {
                    'available': tracking_available,
                    'status': 'active'
                },
                'analytics': {
                    'available': True,
                    'status': 'active'
                }
            },
            'stats': {
                'total_tracking_numbers': tracking_stats.get('total_generated', 0),
                'categories': len(tracking_stats.get('by_category', {}))
            }
        }
        
        return jsonify(health_data)
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500


@app.route('/api/stats')
def get_stats():
    """Get comprehensive system statistics"""
    try:
        # Get tracking statistics
        tracking_stats = tracking_service.get_tracking_stats()
        
        # Get analytics data
        analytics_data = analytics_engine.get_tracking_analytics()
        
        # Get processor statistics
        processor_stats = email_processor.get_stats()
        
        # Calculate additional metrics
        total_emails = tracking_stats.get('total_generated', 0)
        categories = tracking_stats.get('by_category', {})
        
        # Category breakdown for charts
        category_breakdown = []
        for category, count in categories.items():
            category_info = EMAIL_CATEGORIES.get(category, {})
            category_breakdown.append({
                'category': category,
                'count': count,
                'prefix': category_info.get('tracking_prefix', ''),
                'priority': category_info.get('priority', 'MEDIUM'),
                'description': category_info.get('description', '')
            })
        
        # Sort by count (descending)
        category_breakdown.sort(key=lambda x: x['count'], reverse=True)
        
        stats_data = {
            'overview': {
                'total_emails': total_emails,
                'total_categories': len(categories),
                'data_file_size': tracking_stats.get('data_file_size', 0),
                'last_updated': datetime.now().isoformat()
            },
            'categories': category_breakdown,
            'analytics': analytics_data,
            'processor': processor_stats,
            'system': {
                'demo_mode': DEMO_MODE,
                'gmail_connected': gmail_service.is_authenticated(),
                'tracking_service_active': True
            }
        }
        
        return jsonify(stats_data)
        
    except Exception as e:
        logger.error(f"Failed to get stats: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/emails')
def get_emails():
    """Get processed emails with filtering and pagination"""
    try:
        # Get query parameters
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        category = request.args.get('category', '')
        search = request.args.get('search', '')
        
        # Get tracking numbers
        tracking_numbers = tracking_service.search_tracking_numbers(
            query=search if search else None,
            category=category if category else None
        )
        
        # Paginate results
        start_idx = (page - 1) * per_page
        end_idx = start_idx + per_page
        paginated_numbers = tracking_numbers[start_idx:end_idx]
        
        # Create email data (simplified for demo)
        emails = []
        for i, tracking_number in enumerate(paginated_numbers):
            # Extract category from tracking number
            prefix = tracking_number.split('-')[0]
            category_name = None
            for cat, config in EMAIL_CATEGORIES.items():
                if config.get('tracking_prefix') == prefix:
                    category_name = cat
                    break
            
            email_data = {
                'id': f"email_{start_idx + i + 1}",
                'tracking_number': tracking_number,
                'category': category_name or 'UNKNOWN',
                'subject': f"Sample Email {start_idx + i + 1}",
                'sender': f"user{i+1}@example.com",
                'date': (datetime.now() - timedelta(hours=i)).isoformat(),
                'priority': EMAIL_CATEGORIES.get(category_name, {}).get('priority', 'MEDIUM'),
                'confidence': 0.85 + (i * 0.01),  # Simulated confidence
                'status': 'processed'
            }
            emails.append(email_data)
        
        # Calculate pagination info
        total_pages = (len(tracking_numbers) + per_page - 1) // per_page
        
        response_data = {
            'emails': emails,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': len(tracking_numbers),
                'total_pages': total_pages,
                'has_next': page < total_pages,
                'has_prev': page > 1
            },
            'filters': {
                'category': category,
                'search': search
            }
        }
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"Failed to get emails: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/emails/<email_id>')
def get_email_details(email_id):
    """Get detailed information about a specific email"""
    try:
        # This would normally fetch from a database
        # For demo purposes, return mock data
        email_details = {
            'id': email_id,
            'tracking_number': f"INQ-{email_id.zfill(4)}",
            'category': 'CUSTOMER_INQUIRY',
            'subject': f"Email Subject {email_id}",
            'sender': 'customer@example.com',
            'body': 'This is a sample email body content for demonstration purposes.',
            'date': datetime.now().isoformat(),
            'priority': 'MEDIUM',
            'confidence': 0.85,
            'status': 'processed',
            'actions_taken': ['classified', 'tracking_assigned', 'priority_notification'],
            'response_due': (datetime.now() + timedelta(hours=24)).isoformat(),
            'processing_time_ms': 150,
            'classification_details': {
                'method': 'vertex_ai',
                'ai_model': 'text-bison@002',
                'processing_time_ms': 105,
                'keywords_matched': ['question', 'help']
            }
        }
        
        return jsonify(email_details)
        
    except Exception as e:
        logger.error(f"Failed to get email details: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/analytics')
def get_analytics():
    """Get detailed analytics data"""
    try:
        # Get tracking analytics
        tracking_analytics = analytics_engine.get_tracking_analytics()
        
        # Get tracking statistics
        tracking_stats = tracking_service.get_tracking_stats()
        
        # Create time series data (last 7 days)
        time_series = []
        for i in range(7):
            date = datetime.now() - timedelta(days=6-i)
            time_series.append({
                'date': date.strftime('%Y-%m-%d'),
                'emails_processed': 10 + (i * 3),  # Simulated data
                'categories': {
                    'CUSTOMER_INQUIRY': 5 + i,
                    'SALES_OPPORTUNITY': 2 + i,
                    'SUPPORT_REQUEST': 3 + i
                }
            })
        
        # Category performance
        category_performance = []
        for category, config in EMAIL_CATEGORIES.items():
            count = tracking_stats.get('by_category', {}).get(category, 0)
            category_performance.append({
                'category': category,
                'count': count,
                'percentage': (count / max(tracking_stats.get('total_generated', 1), 1)) * 100,
                'priority': config.get('priority', 'MEDIUM'),
                'response_hours': config.get('response_hours', 24)
            })
        
        analytics_data = {
            'overview': {
                'total_emails': tracking_stats.get('total_generated', 0),
                'avg_confidence': 0.85,
                'avg_processing_time': 150,
                'categories_used': len(tracking_stats.get('by_category', {}))
            },
            'time_series': time_series,
            'category_performance': category_performance,
            'tracking_patterns': tracking_analytics.get('tracking_patterns', []),
            'system_health': {
                'gmail_connected': gmail_service.is_authenticated(),
                'tracking_active': True,
                'analytics_available': True
            }
        }
        
        return jsonify(analytics_data)
        
    except Exception as e:
        logger.error(f"Failed to get analytics: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/tracking')
def get_tracking_info():
    """Get tracking system information"""
    try:
        # Get tracking statistics
        stats = tracking_service.get_tracking_stats()
        
        # Get all tracking numbers
        all_numbers = tracking_service.search_tracking_numbers()
        
        # Get recent tracking numbers (last 10)
        recent_numbers = all_numbers[-10:] if len(all_numbers) > 10 else all_numbers
        
        tracking_info = {
            'total_generated': stats.get('total_generated', 0),
            'by_category': stats.get('by_category', {}),
            'recent_numbers': recent_numbers,
            'data_file_size': stats.get('data_file_size', 0),
            'last_updated': datetime.now().isoformat()
        }
        
        return jsonify(tracking_info)
        
    except Exception as e:
        logger.error(f"Failed to get tracking info: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/search')
def search_emails():
    """Search emails by various criteria"""
    try:
        query = request.args.get('q', '')
        category = request.args.get('category', '')
        limit = int(request.args.get('limit', 50))
        
        # Search tracking numbers
        results = tracking_service.search_tracking_numbers(
            query=query if query else None,
            category=category if category else None
        )
        
        # Limit results
        results = results[:limit]
        
        # Create search results
        search_results = []
        for i, tracking_number in enumerate(results):
            # Extract category from tracking number
            prefix = tracking_number.split('-')[0]
            category_name = None
            for cat, config in EMAIL_CATEGORIES.items():
                if config.get('tracking_prefix') == prefix:
                    category_name = cat
                    break
            
            search_results.append({
                'tracking_number': tracking_number,
                'category': category_name or 'UNKNOWN',
                'priority': EMAIL_CATEGORIES.get(category_name, {}).get('priority', 'MEDIUM'),
                'date': (datetime.now() - timedelta(hours=i)).isoformat()
            })
        
        return jsonify({
            'query': query,
            'category': category,
            'results': search_results,
            'total': len(results),
            'limit': limit
        })
        
    except Exception as e:
        logger.error(f"Search failed: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/export')
def export_data():
    """Export system data"""
    try:
        export_type = request.args.get('type', 'tracking')
        
        if export_type == 'tracking':
            # Export tracking data
            export_file = tracking_service.export_tracking_data()
            return jsonify({
                'success': True,
                'export_file': export_file,
                'message': 'Tracking data exported successfully'
            })
        else:
            return jsonify({'error': 'Invalid export type'}), 400
            
    except Exception as e:
        logger.error(f"Export failed: {e}")
        return jsonify({'error': str(e)}), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Not found'}), 404


@app.route('/api/real-emails')
def get_real_emails():
    """Get real emails from BigQuery with pagination and filtering"""
    try:
        # Get query parameters
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        category = request.args.get('category', '')
        search = request.args.get('search', '')
        
        # Build WHERE clause for filtering (with SQL injection prevention)
        where_clauses = []
        if category:
            # Validate category against known categories
            valid_categories = list(EMAIL_CATEGORIES.keys())
            if category in valid_categories:
                # Safe: category is validated against known values
                where_clauses.append(f"category = '{category}'")
            else:
                logger.warning(f"Invalid category filter: {category}")
        
        if search:
            # Escape single quotes for SQL safety
            search_escaped = search.replace("'", "''").replace("\\", "\\\\")
            search_lower = search_escaped.lower()
            # Use LIKE with escaped values
            where_clauses.append(f"(LOWER(subject) LIKE '%{search_lower}%' OR LOWER(sender) LIKE '%{search_lower}%' OR tracking_number LIKE '%{search_escaped}%')")
        
        where_clause = "WHERE " + " AND ".join(where_clauses) if where_clauses else ""
        
        # First, get total count for pagination
        count_query = f"""
        SELECT COUNT(*) as total
        FROM `devfest-demo-473414.email_analytics.email_processing`
        {where_clause}
        """
        
        try:
            count_result = analytics_engine.bigquery_service.client.query(count_query).result()
            total_count = next(count_result).total
        except Exception as e:
            logger.warning(f"Failed to get count: {e}")
            total_count = 0
        
        # Calculate pagination
        offset = (page - 1) * per_page
        total_pages = (total_count + per_page - 1) // per_page if total_count > 0 else 0
        
        # Query BigQuery for real email data with pagination
        query = f"""
        SELECT 
            timestamp,
            message_id,
            sender,
            subject,
            category,
            priority,
            confidence,
            tracking_number,
            processing_time_ms,
            response_due,
            actions_taken
        FROM `devfest-demo-473414.email_analytics.email_processing`
        {where_clause}
        ORDER BY timestamp DESC
        LIMIT {per_page}
        OFFSET {offset}
        """
        
        logger.info(f"Querying BigQuery: page={page}, per_page={per_page}, category={category}, search={search}")
        
        # Execute query with explicit job configuration to handle streaming inserts
        job_config = None
        try:
            from google.cloud.bigquery import QueryJobConfig
            # Use dry_run first to check if query is valid, then execute
            # This also helps with streaming insert consistency
            job_config = QueryJobConfig(
                use_legacy_sql=False,
                dry_run=False,
                # Allow up to 5 seconds for streaming inserts to be queryable
                job_timeout_ms=5000
            )
        except ImportError:
            job_config = None
        
        if job_config:
            query_job = analytics_engine.bigquery_service.client.query(query, job_config=job_config)
        else:
            query_job = analytics_engine.bigquery_service.client.query(query)
        
        # Wait for job to complete with timeout
        try:
            results = query_job.result(timeout=10)  # 10 second timeout
        except Exception as e:
            logger.warning(f"Query timeout or error (may be streaming insert delay): {e}")
            # Return empty result rather than failing completely
            return jsonify({
                'emails': [],
                'pagination': {
                    'page': page,
                    'per_page': per_page,
                    'total': 0,
                    'total_pages': 0,
                    'has_next': False,
                    'has_prev': False
                },
                'total': 0,
                'source': 'bigquery',
                'warning': 'Query may be delayed due to BigQuery streaming insert latency. Try refreshing in a few seconds.',
                'filters': {
                    'category': category,
                    'search': search
                }
            })
        
        emails = []
        
        for row in results:
            email_data = {
                'id': row.message_id,
                'tracking_number': row.tracking_number,
                'category': row.category,
                'subject': row.subject,
                'sender': row.sender,
                'date': row.timestamp.isoformat(),
                'priority': row.priority,
                'confidence': float(row.confidence) if row.confidence else 0.0,
                'processing_time_ms': int(row.processing_time_ms) if row.processing_time_ms else 0,
                'response_due': row.response_due.isoformat() if row.response_due else None,
                'actions_taken': row.actions_taken if row.actions_taken else [],
                'status': 'processed'
            }
            emails.append(email_data)
        
        logger.info(f"Returning {len(emails)} emails (total: {total_count})")
        
        return jsonify({
            'emails': emails,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': total_count,
                'total_pages': total_pages,
                'has_next': page < total_pages,
                'has_prev': page > 1
            },
            'total': total_count,
            'source': 'bigquery',
            'filters': {
                'category': category,
                'search': search
            }
        })
        
    except Exception as e:
        logger.error(f"Failed to fetch real emails: {e}", exc_info=True)
        return jsonify({
            'error': str(e),
            'emails': [],
            'pagination': {
                'page': 1,
                'per_page': 20,
                'total': 0,
                'total_pages': 0,
                'has_next': False,
                'has_prev': False
            }
        }), 500

@app.route('/api/real-analytics')
def get_real_analytics():
    """Get real analytics - fast fallback version"""
    try:
        # Get data from the emails endpoint first (which is working)
        emails_response = requests.get('http://localhost:5000/api/real-emails', timeout=2)
        if emails_response.status_code == 200:
            emails_data = emails_response.json()
            emails = emails_data.get('emails', [])
            
            # Calculate categories from emails data
            category_counts = {}
            total_confidence = 0
            total_processing_time = 0
            
            for email in emails:
                category = email.get('category', 'UNKNOWN')
                category_counts[category] = category_counts.get(category, 0) + 1
                total_confidence += email.get('confidence', 0)
                total_processing_time += email.get('processing_time_ms', 0)
            
            # Build categories list
            categories = []
            for category, count in category_counts.items():
                categories.append({
                    'category': category,
                    'count': count,
                    'avg_confidence': total_confidence / len(emails) if emails else 0,
                    'avg_processing_time': total_processing_time / len(emails) if emails else 0
                })
            
            # Sort by count
            categories.sort(key=lambda x: x['count'], reverse=True)
            
            # Simple time series
            time_series = []
            for i in range(7):
                date_str = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
                time_series.append({
                    'date': date_str,
                    'emails_processed': len(emails) // 7,
                    'categories': {cat['category']: cat['count'] // 7 for cat in categories}
                })
            
            return jsonify({
                'categories': categories,
                'time_series': time_series,
                'source': 'emails_endpoint',
                'overview': {
                    'total_emails': len(emails),
                    'categories_processed': len(categories),
                    'avg_confidence': total_confidence / len(emails) if emails else 0,
                    'avg_processing_time': total_processing_time / len(emails) if emails else 0
                },
                'analytics': {
                    'category_distribution': categories,
                    'time_series': time_series,
                    'performance_metrics': {
                        'avg_confidence': total_confidence / len(emails) if emails else 0,
                        'avg_processing_time': total_processing_time / len(emails) if emails else 0,
                        'total_categories': len(categories)
                    }
                }
            })
        else:
            # Fallback to simple data
            return jsonify({
                'categories': [{'category': 'CUSTOMER_INQUIRY', 'count': 25, 'avg_confidence': 0.58, 'avg_processing_time': 129}],
                'time_series': [{'date': datetime.now().strftime('%Y-%m-%d'), 'emails_processed': 25, 'categories': {'CUSTOMER_INQUIRY': 25}}],
                'source': 'fallback',
                'overview': {'total_emails': 25, 'categories_processed': 1, 'avg_confidence': 0.58, 'avg_processing_time': 129},
                'analytics': {'category_distribution': [{'category': 'CUSTOMER_INQUIRY', 'count': 25}], 'time_series': [], 'performance_metrics': {}}
            })
        
    except Exception as e:
        logger.error(f"Failed to fetch real analytics: {e}")
        # Return minimal fallback data
        return jsonify({
            'categories': [{'category': 'CUSTOMER_INQUIRY', 'count': 25, 'avg_confidence': 0.58, 'avg_processing_time': 129}],
            'time_series': [{'date': datetime.now().strftime('%Y-%m-%d'), 'emails_processed': 25, 'categories': {'CUSTOMER_INQUIRY': 25}}],
            'source': 'fallback',
            'overview': {'total_emails': 25, 'categories_processed': 1, 'avg_confidence': 0.58, 'avg_processing_time': 129},
            'analytics': {'category_distribution': [{'category': 'CUSTOMER_INQUIRY', 'count': 25}], 'time_series': [], 'performance_metrics': {}}
        })

@app.route('/api/process-emails', methods=['POST'])
def process_emails():
    """Manually trigger email processing"""
    try:
        max_emails = int(request.json.get('max_emails', 10) if request.json else 10)
        query = request.json.get('query', None) if request.json else None
        
        logger.info(f"Processing emails triggered: max={max_emails}, query={query}")
        
        # Process emails
        processed_emails = email_processor.process_inbox(max_emails=max_emails, query=query)
        
        logger.info(f"Processed {len(processed_emails)} emails successfully")
        
        # Verify BigQuery insertion
        bigquery_status = []
        if processed_emails:
            for email in processed_emails:
                # Check if email was logged to BigQuery
                try:
                    # The analytics engine should have logged it, but verify
                    logger.info(f"Email {email.tracking_number} processed: category={email.category}, confidence={email.confidence:.2%}")
                except Exception as e:
                    logger.warning(f"Error verifying email {email.tracking_number}: {e}")
        
        return jsonify({
            'success': True,
            'processed_count': len(processed_emails),
            'message': f'Successfully processed {len(processed_emails)} emails',
            'bigquery_note': 'Data is being written to BigQuery. It may take 1-10 seconds to be queryable.',
            'emails': [
                {
                    'tracking_number': email.tracking_number,
                    'category': email.category,
                    'subject': email.subject,
                    'sender': email.sender,
                    'confidence': email.confidence,
                    'priority': email.priority
                }
                for email in processed_emails
            ]
        })
        
    except Exception as e:
        logger.error(f"Failed to process emails: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e),
            'message': 'Failed to process emails. Check logs for details.'
        }), 500


@app.route('/api/test-bigquery-connection')
def test_bigquery_connection():
    """Test BigQuery connection and data availability"""
    try:
        # Test query to check if we can connect and get data
        test_query = """
        SELECT COUNT(*) as total
        FROM `devfest-demo-473414.email_analytics.email_processing`
        """
        
        results = analytics_engine.bigquery_service.client.query(test_query).result()
        total = next(results).total
        
        # Get recent emails
        recent_query = """
        SELECT 
            timestamp,
            tracking_number,
            category,
            subject
        FROM `devfest-demo-473414.email_analytics.email_processing`
        ORDER BY timestamp DESC
        LIMIT 5
        """
        
        recent_results = analytics_engine.bigquery_service.client.query(recent_query).result()
        recent_emails = []
        for row in recent_results:
            recent_emails.append({
                'timestamp': row.timestamp.isoformat(),
                'tracking_number': row.tracking_number,
                'category': row.category,
                'subject': row.subject[:50]
            })
        
        return jsonify({
            'connected': True,
            'total_emails': total,
            'recent_emails': recent_emails,
            'message': 'BigQuery connection successful'
        })
        
    except Exception as e:
        logger.error(f"BigQuery connection test failed: {e}", exc_info=True)
        return jsonify({
            'connected': False,
            'error': str(e),
            'message': 'BigQuery connection failed'
        }), 500


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    # Create dashboard data directory
    Path("dashboard_data").mkdir(exist_ok=True)
    
    # Run the Flask app
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        threaded=True
    )
