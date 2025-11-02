#!/usr/bin/env python3
"""
Universal Email AI Platform - Main Demo Runner
DevFest Atlanta 2025
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.processor import EmailProcessor
from src.analytics import AnalyticsEngine
from src.config import EMAIL_CATEGORIES, DEMO_MODE
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def print_banner():
    """Print demo banner"""
    print("=" * 80)
    print("Universal Email AI Platform - DevFest Atlanta 2025")
    print("Intelligent Email Processing for Any Business")
    print("=" * 80)
    print()

def print_categories():
    """Print available email categories"""
    print("📋 Email Categories:")
    print("-" * 80)
    print(f"{'Prefix':<8} {'Category':<22} {'Priority':<10} {'SLA':<12} {'Description'}")
    print("-" * 80)
    
    for category, config in EMAIL_CATEGORIES.items():
        print(f"{config['tracking_prefix']:<8} "
              f"{category:<22} "
              f"{config['priority']:<10} "
              f"{config['response_hours']}h{' ':<10} "
              f"{config['description']}")
    print()

def print_results(processed_emails):
    """Print processing results"""
    if not processed_emails:
        print("⚠️  No emails processed")
        return
    
    print(f"✅ Processed {len(processed_emails)} emails")
    print()
    print("📊 Processing Results:")
    print("-" * 80)
    
    for email in processed_emails:
        print(f"\n{email.tracking_number} | {email.category} | {email.priority}")
        print(f"  From: {email.sender}")
        print(f"  Subject: {email.subject[:60]}...")
        print(f"  Confidence: {email.confidence:.2%}")
        print(f"  Response Due: {email.response_due.strftime('%Y-%m-%d %H:%M')}")
        print(f"  Processing Time: {email.processing_time_ms}ms")
        print(f"  Actions: {', '.join(email.actions_taken[:3])}")
    
    print()

def print_analytics(analytics, num_emails):
    """Print analytics and ROI"""
    print("📈 System Analytics:")
    print("-" * 80)
    
    stats = analytics.get_processing_stats(days=30)
    if stats and stats.get('total_emails', 0) > 0:
        print(f"  Total Emails (30 days): {stats.get('total_emails', 0)}")
        print(f"  Average Confidence: {stats.get('avg_confidence', 0):.2%}")
        print(f"  Average Processing Time: {stats.get('avg_processing_time', 0):.0f}ms")
        print()
    
    print("💰 Return on Investment:")
    print("-" * 80)
    
    roi = analytics.calculate_roi(num_emails)
    print(f"  Emails Processed: {roi['emails_processed']}")
    print(f"  Time Saved: {roi['time_saved_hours']} hours")
    print(f"  Cost Savings: ${roi['cost_savings']:.2f}")
    print(f"  AI Costs: ${roi['ai_costs']:.2f}")
    print(f"  Net Savings: ${roi['net_savings']:.2f}")
    print(f"  ROI: {roi['roi_percentage']:.0f}%")
    print(f"  Efficiency Gain: {roi['efficiency_gain']}")
    print()

def main():
    """Main demo execution"""
    try:
        # Print banner
        print_banner()
        
        # Show categories
        print_categories()
        
        # Initialize system
        print("🚀 Initializing email processor...")
        # Get project ID from environment or use default
        project_id = os.getenv('GOOGLE_CLOUD_PROJECT', 'devfest-demo-473414')
        processor = EmailProcessor(project_id=project_id)
        analytics = processor.analytics  # Use the analytics from processor
        print("✅ System ready!")
        print()
        
        # Get max emails
        if DEMO_MODE:
            max_emails = 10
            print(f"📧 Demo Mode: Processing up to {max_emails} emails...")
        else:
            try:
                max_emails = int(input("Enter number of emails to process (default 10): ") or 10)
            except ValueError:
                max_emails = 10
        
        print()
        print("Processing inbox...")
        print()
        
        # Process emails
        processed_emails = processor.process_inbox(max_emails=max_emails)
        
        # Print results
        print()
        print_results(processed_emails)
        
        # Print analytics
        print_analytics(analytics, len(processed_emails))
        
        print("=" * 80)
        print("Demo Complete! 🎉")
        print("=" * 80)
        print()
        print("Next Steps:")
        print("  • View dashboard: cd dashboard && python3 app.py")
        print("  • Check BigQuery: https://console.cloud.google.com/bigquery")
        print("  • Customize categories: edit src/config.py")
        print("  • Add integrations: see docs/CUSTOMIZATION.md")
        print()
        
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Demo failed: {e}", exc_info=True)
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("  1. Check authentication: python3 scripts/verify_setup.py")
        print("  2. Verify Gmail OAuth: python3 scripts/gmail_oauth_setup.py")
        print("  3. Check logs: email_ai.log")
        sys.exit(1)

if __name__ == "__main__":
    main()