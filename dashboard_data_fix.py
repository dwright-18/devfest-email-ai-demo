
# Add this to src/dashboard/app.py after the existing routes

@app.route('/api/real-emails')
def get_real_emails():
    """Get real emails from BigQuery"""
    try:
        # Query BigQuery for real email data
        query = """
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
        ORDER BY timestamp DESC
        LIMIT 50
        """
        
        results = analytics_engine.bigquery_service.client.query(query).result()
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
                'confidence': row.confidence,
                'processing_time_ms': row.processing_time_ms,
                'response_due': row.response_due.isoformat(),
                'actions_taken': row.actions_taken,
                'status': 'processed'
            }
            emails.append(email_data)
        
        return jsonify({
            'emails': emails,
            'total': len(emails),
            'source': 'bigquery'
        })
        
    except Exception as e:
        logger.error(f"Failed to fetch real emails: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/real-analytics')
def get_real_analytics():
    """Get real analytics from BigQuery"""
    try:
        # Query for category distribution
        category_query = """
        SELECT 
            category,
            COUNT(*) as count,
            AVG(confidence) as avg_confidence,
            AVG(processing_time_ms) as avg_processing_time
        FROM `devfest-demo-473414.email_analytics.email_processing`
        GROUP BY category
        ORDER BY count DESC
        """
        
        category_results = analytics_engine.bigquery_service.client.query(category_query).result()
        categories = []
        
        for row in category_results:
            categories.append({
                'category': row.category,
                'count': row.count,
                'avg_confidence': row.avg_confidence,
                'avg_processing_time': row.avg_processing_time
            })
        
        # Query for time series data
        time_series_query = """
        SELECT 
            DATE(timestamp) as date,
            COUNT(*) as emails_processed,
            category,
            COUNT(*) as category_count
        FROM `devfest-demo-473414.email_analytics.email_processing`
        WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
        GROUP BY DATE(timestamp), category
        ORDER BY date DESC
        """
        
        time_results = analytics_engine.bigquery_service.client.query(time_series_query).result()
        time_series = {}
        
        for row in time_results:
            date_str = row.date.strftime('%Y-%m-%d')
            if date_str not in time_series:
                time_series[date_str] = {
                    'date': date_str,
                    'emails_processed': 0,
                    'categories': {}
                }
            time_series[date_str]['emails_processed'] += row.emails_processed
            time_series[date_str]['categories'][row.category] = row.category_count
        
        return jsonify({
            'categories': categories,
            'time_series': list(time_series.values()),
            'source': 'bigquery'
        })
        
    except Exception as e:
        logger.error(f"Failed to fetch real analytics: {e}")
        return jsonify({'error': str(e)}), 500
