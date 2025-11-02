"""
Email AI Configuration
Defines email categories, priorities, and business rules
"""

# Email categories with their configurations
EMAIL_CATEGORIES = {
    'CUSTOMER_INQUIRY': {
        'keywords': ['question', 'help', 'inquiry', 'how to', 'what is', 'can you', 'support'],
        'tracking_prefix': 'INQ',
        'priority': 'MEDIUM',
        'response_hours': 24,
        'description': 'General customer questions and inquiries'
    },
    'SALES_OPPORTUNITY': {
        'keywords': ['buy', 'purchase', 'price', 'quote', 'cost', 'order', 'sales', 'interested'],
        'tracking_prefix': 'SALE',
        'priority': 'HIGH',
        'response_hours': 4,
        'description': 'Sales leads and purchase inquiries'
    },
    'SUPPORT_REQUEST': {
        'keywords': ['bug', 'error', 'issue', 'problem', 'not working', 'broken', 'fix', 'technical'],
        'tracking_prefix': 'SUP',
        'priority': 'HIGH',
        'response_hours': 8,
        'description': 'Technical support and troubleshooting'
    },
    'BILLING_PAYMENT': {
        'keywords': ['payment', 'billing', 'invoice', 'charge', 'refund', 'money', 'cost', 'subscription'],
        'tracking_prefix': 'BIL',
        'priority': 'MEDIUM',
        'response_hours': 24,
        'description': 'Billing and payment related matters'
    },
    'PARTNERSHIP': {
        'keywords': ['partnership', 'collaborate', 'partner', 'business', 'opportunity', 'deal'],
        'tracking_prefix': 'PART',
        'priority': 'MEDIUM',
        'response_hours': 48,
        'description': 'Business partnership opportunities'
    },
    'COMPLAINT': {
        'keywords': ['complaint', 'angry', 'upset', 'disappointed', 'terrible', 'awful', 'hate'],
        'tracking_prefix': 'COMP',
        'priority': 'CRITICAL',
        'response_hours': 2,
        'description': 'Customer complaints and issues'
    },
    'APPOINTMENT': {
        'keywords': ['meeting', 'appointment', 'schedule', 'calendar', 'call', 'demo', 'visit'],
        'tracking_prefix': 'APPT',
        'priority': 'MEDIUM',
        'response_hours': 12,
        'description': 'Scheduling and appointment requests'
    },
    'FEEDBACK': {
        'keywords': ['feedback', 'suggestion', 'improve', 'better', 'feature', 'idea', 'recommendation'],
        'tracking_prefix': 'FEED',
        'priority': 'LOW',
        'response_hours': 72,
        'description': 'Customer feedback and suggestions'
    }
}

# Priority levels
PRIORITY_LEVELS = {
    'CRITICAL': {'value': 4, 'color': 'red', 'response_hours': 2},
    'HIGH': {'value': 3, 'color': 'orange', 'response_hours': 8},
    'MEDIUM': {'value': 2, 'color': 'yellow', 'response_hours': 24},
    'LOW': {'value': 1, 'color': 'green', 'response_hours': 72}
}

# Demo mode settings
DEMO_MODE = True  # Set to False for production

# Processing settings
MAX_EMAILS_PER_BATCH = 50
PROCESSING_INTERVAL_SECONDS = 30

# Vertex AI settings
VERTEX_AI_MODEL = 'text-bison@002'
VERTEX_AI_MAX_TOKENS = 1024
VERTEX_AI_TEMPERATURE = 0.1

# Analytics settings
ANALYTICS_RETENTION_DAYS = 365
ROI_CALCULATION_HOURS_SAVED_PER_EMAIL = 0.5
ROI_CALCULATION_HOURLY_RATE = 25.0
