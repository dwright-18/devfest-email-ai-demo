-- BigQuery Analytics Queries for Email AI Platform
-- These queries provide insights into email processing performance and ROI

-- =============================================================================
-- EMAIL PROCESSING ANALYTICS
-- =============================================================================

-- 1. Email volume by category (last 30 days)
SELECT 
    category,
    COUNT(*) as email_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 2) as percentage
FROM `{project_id}.email_analytics.email_processing`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY category
ORDER BY email_count DESC;

-- 2. Processing performance over time
SELECT 
    DATE(timestamp) as date,
    COUNT(*) as emails_processed,
    ROUND(AVG(processing_time_ms), 2) as avg_processing_time_ms,
    ROUND(AVG(confidence), 3) as avg_confidence
FROM `{project_id}.email_analytics.email_processing`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
GROUP BY DATE(timestamp)
ORDER BY date DESC;

-- 3. Priority distribution
SELECT 
    priority,
    COUNT(*) as count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 2) as percentage
FROM `{project_id}.email_analytics.email_processing`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY priority
ORDER BY 
    CASE priority
        WHEN 'CRITICAL' THEN 1
        WHEN 'HIGH' THEN 2
        WHEN 'MEDIUM' THEN 3
        WHEN 'LOW' THEN 4
    END;

-- =============================================================================
-- CATEGORY ANALYTICS
-- =============================================================================

-- 4. Category performance metrics
SELECT 
    category,
    COUNT(*) as total_emails,
    ROUND(AVG(confidence), 3) as avg_confidence,
    ROUND(AVG(processing_time_ms), 2) as avg_processing_time_ms,
    ROUND(AVG(EXTRACT(HOUR FROM (response_due - timestamp))), 1) as avg_response_time_hours
FROM `{project_id}.email_analytics.email_processing`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY category
ORDER BY total_emails DESC;

-- 5. Top senders by category
SELECT 
    category,
    sender,
    COUNT(*) as email_count,
    ROUND(AVG(confidence), 3) as avg_confidence
FROM `{project_id}.email_analytics.email_processing`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY category, sender
HAVING COUNT(*) >= 2
ORDER BY category, email_count DESC;

-- 6. Classification method effectiveness
SELECT 
    classification_method,
    COUNT(*) as total_classifications,
    ROUND(AVG(confidence), 3) as avg_confidence,
    ROUND(AVG(processing_time_ms), 2) as avg_processing_time_ms
FROM `{project_id}.email_analytics.email_processing`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY classification_method
ORDER BY total_classifications DESC;

-- =============================================================================
-- ROI AND COST ANALYTICS
-- =============================================================================

-- 7. Daily ROI calculation
WITH daily_stats AS (
    SELECT 
        DATE(timestamp) as date,
        COUNT(*) as emails_processed,
        AVG(processing_time_ms) as avg_processing_time_ms
    FROM `{project_id}.email_analytics.email_processing`
    WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
    GROUP BY DATE(timestamp)
)
SELECT 
    date,
    emails_processed,
    ROUND(emails_processed * 0.5, 2) as time_saved_hours,
    ROUND(emails_processed * 0.5 * 25.0, 2) as cost_savings,
    ROUND(emails_processed * 0.005, 2) as ai_costs,
    ROUND((emails_processed * 0.5 * 25.0) - (emails_processed * 0.005), 2) as net_savings,
    ROUND(((emails_processed * 0.5 * 25.0) - (emails_processed * 0.005)) / (emails_processed * 0.005) * 100, 2) as roi_percentage
FROM daily_stats
ORDER BY date DESC;

-- 8. Monthly ROI summary
WITH monthly_stats AS (
    SELECT 
        EXTRACT(YEAR FROM timestamp) as year,
        EXTRACT(MONTH FROM timestamp) as month,
        COUNT(*) as emails_processed
    FROM `{project_id}.email_analytics.email_processing`
    WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 12 MONTH)
    GROUP BY EXTRACT(YEAR FROM timestamp), EXTRACT(MONTH FROM timestamp)
)
SELECT 
    year,
    month,
    emails_processed,
    ROUND(emails_processed * 0.5, 2) as time_saved_hours,
    ROUND(emails_processed * 0.5 * 25.0, 2) as cost_savings,
    ROUND(emails_processed * 0.005, 2) as ai_costs,
    ROUND((emails_processed * 0.5 * 25.0) - (emails_processed * 0.005), 2) as net_savings
FROM monthly_stats
ORDER BY year DESC, month DESC;

-- =============================================================================
-- PERFORMANCE ANALYTICS
-- =============================================================================

-- 9. Processing time trends
SELECT 
    DATE(timestamp) as date,
    ROUND(AVG(processing_time_ms), 2) as avg_processing_time_ms,
    ROUND(MIN(processing_time_ms), 2) as min_processing_time_ms,
    ROUND(MAX(processing_time_ms), 2) as max_processing_time_ms,
    COUNT(*) as emails_processed
FROM `{project_id}.email_analytics.email_processing`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
GROUP BY DATE(timestamp)
ORDER BY date DESC;

-- 10. Confidence score distribution
SELECT 
    CASE 
        WHEN confidence >= 0.9 THEN 'Very High (90-100%)'
        WHEN confidence >= 0.8 THEN 'High (80-89%)'
        WHEN confidence >= 0.7 THEN 'Medium (70-79%)'
        WHEN confidence >= 0.6 THEN 'Low (60-69%)'
        ELSE 'Very Low (<60%)'
    END as confidence_range,
    COUNT(*) as count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 2) as percentage
FROM `{project_id}.email_analytics.email_processing`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY 
    CASE 
        WHEN confidence >= 0.9 THEN 'Very High (90-100%)'
        WHEN confidence >= 0.8 THEN 'High (80-89%)'
        WHEN confidence >= 0.7 THEN 'Medium (70-79%)'
        WHEN confidence >= 0.6 THEN 'Low (60-69%)'
        ELSE 'Very Low (<60%)'
    END
ORDER BY 
    CASE 
        WHEN confidence >= 0.9 THEN 1
        WHEN confidence >= 0.8 THEN 2
        WHEN confidence >= 0.7 THEN 3
        WHEN confidence >= 0.6 THEN 4
        ELSE 5
    END;

-- =============================================================================
-- BUSINESS INTELLIGENCE QUERIES
-- =============================================================================

-- 11. Email volume by hour of day
SELECT 
    EXTRACT(HOUR FROM timestamp) as hour_of_day,
    COUNT(*) as email_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 2) as percentage
FROM `{project_id}.email_analytics.email_processing`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY EXTRACT(HOUR FROM timestamp)
ORDER BY hour_of_day;

-- 12. Response time analysis
SELECT 
    category,
    priority,
    COUNT(*) as email_count,
    ROUND(AVG(EXTRACT(HOUR FROM (response_due - timestamp))), 1) as avg_response_time_hours,
    ROUND(MIN(EXTRACT(HOUR FROM (response_due - timestamp))), 1) as min_response_time_hours,
    ROUND(MAX(EXTRACT(HOUR FROM (response_due - timestamp))), 1) as max_response_time_hours
FROM `{project_id}.email_analytics.email_processing`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY category, priority
ORDER BY category, priority;

-- 13. Keyword matching effectiveness
SELECT 
    category,
    ARRAY_LENGTH(keywords_matched) as keywords_found,
    COUNT(*) as email_count,
    ROUND(AVG(confidence), 3) as avg_confidence
FROM `{project_id}.email_analytics.email_processing`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
  AND ARRAY_LENGTH(keywords_matched) > 0
GROUP BY category, ARRAY_LENGTH(keywords_matched)
ORDER BY category, keywords_found DESC;

-- =============================================================================
-- ALERTING AND MONITORING QUERIES
-- =============================================================================

-- 14. High-priority emails requiring attention
SELECT 
    tracking_number,
    sender,
    subject,
    category,
    priority,
    confidence,
    response_due,
    EXTRACT(HOUR FROM (response_due - CURRENT_TIMESTAMP())) as hours_until_due
FROM `{project_id}.email_analytics.email_processing`
WHERE priority IN ('CRITICAL', 'HIGH')
  AND response_due > CURRENT_TIMESTAMP()
  AND timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 DAY)
ORDER BY priority, response_due;

-- 15. Low confidence classifications requiring review
SELECT 
    tracking_number,
    sender,
    subject,
    category,
    confidence,
    classification_method,
    keywords_matched
FROM `{project_id}.email_analytics.email_processing`
WHERE confidence < 0.7
  AND timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
ORDER BY confidence ASC, timestamp DESC;

-- 16. System performance alerts
SELECT 
    DATE(timestamp) as date,
    COUNT(*) as emails_processed,
    ROUND(AVG(processing_time_ms), 2) as avg_processing_time_ms,
    ROUND(AVG(confidence), 3) as avg_confidence,
    CASE 
        WHEN AVG(processing_time_ms) > 2000 THEN 'SLOW'
        WHEN AVG(confidence) < 0.7 THEN 'LOW_CONFIDENCE'
        ELSE 'NORMAL'
    END as performance_status
FROM `{project_id}.email_analytics.email_processing`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
GROUP BY DATE(timestamp)
HAVING AVG(processing_time_ms) > 2000 OR AVG(confidence) < 0.7
ORDER BY date DESC;
