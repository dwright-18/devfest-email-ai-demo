# BigQuery Analytics Integration Guide

## 📊 Overview

This guide explains how to set up and use BigQuery analytics for your Email AI platform. BigQuery provides powerful analytics capabilities for tracking email processing performance, ROI calculations, and business insights.

## 🏗️ Architecture

```
Email Processing → BigQuery Analytics → Business Intelligence
     ↓                    ↓                      ↓
  Real-time Data    Historical Analytics    ROI & Insights
```

### Data Flow
1. **Email Processing**: Emails are classified and processed
2. **Data Logging**: Processing data is logged to BigQuery
3. **Analytics Queries**: Historical data is analyzed
4. **Business Intelligence**: Insights are generated for decision making

## 📋 BigQuery Schema

### Tables Created

#### 1. `email_processing` - Core Processing Events
```sql
- timestamp: TIMESTAMP (partitioned by day)
- message_id: STRING
- thread_id: STRING  
- sender: STRING
- subject: STRING
- category: STRING
- priority: STRING
- confidence: FLOAT
- tracking_number: STRING
- processing_time_ms: INTEGER
- response_due: TIMESTAMP
- actions_taken: ARRAY<STRING>
- classification_method: STRING
- ai_model: STRING
- keywords_matched: ARRAY<STRING>
```

#### 2. `category_analytics` - Category Distribution
```sql
- date: DATE
- category: STRING
- count: INTEGER
- avg_confidence: FLOAT
- avg_processing_time: FLOAT
- priority_distribution: STRING
```

#### 3. `performance_metrics` - System Performance
```sql
- timestamp: TIMESTAMP
- metric_name: STRING
- metric_value: FLOAT
- metric_unit: STRING
- tags: ARRAY<STRING>
```

#### 4. `roi_analytics` - ROI Calculations
```sql
- date: DATE
- emails_processed: INTEGER
- time_saved_hours: FLOAT
- cost_savings: FLOAT
- ai_costs: FLOAT
- net_savings: FLOAT
- roi_percentage: FLOAT
```

## 🚀 Setup Instructions

### 1. Prerequisites
- Google Cloud Project with BigQuery API enabled
- Service account with BigQuery permissions
- Python environment with dependencies installed

### 2. Environment Configuration
```bash
# Set your Google Cloud project ID
export GOOGLE_CLOUD_PROJECT="devfest-demo-473414"

# Or add to .env file
echo "GOOGLE_CLOUD_PROJECT=devfest-demo-473414" >> .env
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup BigQuery
```bash
# Run the setup script
python scripts/setup_bigquery.py

# Test the integration
python test_bigquery_integration.py
```

## 📊 Analytics Features

### Real-time Analytics
- **Email Volume**: Track emails processed per day/hour
- **Category Distribution**: Monitor email categories and trends
- **Processing Performance**: Track processing times and confidence scores
- **ROI Metrics**: Calculate cost savings and efficiency gains

### Historical Analytics
- **Trend Analysis**: Email volume and performance over time
- **Category Insights**: Most common categories and patterns
- **Performance Monitoring**: System efficiency and bottlenecks
- **Business Intelligence**: ROI calculations and cost analysis

### Key Metrics Tracked
- **Processing Time**: Average time to classify emails
- **Confidence Scores**: AI classification accuracy
- **Category Distribution**: Email type breakdown
- **Priority Levels**: Critical/High/Medium/Low distribution
- **ROI Calculations**: Cost savings vs AI costs
- **Response Times**: SLA compliance tracking

## 🔍 Analytics Queries

### Basic Analytics
```sql
-- Email volume by category (last 30 days)
SELECT 
    category,
    COUNT(*) as email_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 2) as percentage
FROM `project.email_analytics.email_processing`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY category
ORDER BY email_count DESC;
```

### Performance Analytics
```sql
-- Processing performance over time
SELECT 
    DATE(timestamp) as date,
    COUNT(*) as emails_processed,
    ROUND(AVG(processing_time_ms), 2) as avg_processing_time_ms,
    ROUND(AVG(confidence), 3) as avg_confidence
FROM `project.email_analytics.email_processing`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
GROUP BY DATE(timestamp)
ORDER BY date DESC;
```

### ROI Analytics
```sql
-- Daily ROI calculation
WITH daily_stats AS (
    SELECT 
        DATE(timestamp) as date,
        COUNT(*) as emails_processed
    FROM `project.email_analytics.email_processing`
    WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
    GROUP BY DATE(timestamp)
)
SELECT 
    date,
    emails_processed,
    ROUND(emails_processed * 0.5, 2) as time_saved_hours,
    ROUND(emails_processed * 0.5 * 25.0, 2) as cost_savings,
    ROUND(emails_processed * 0.005, 2) as ai_costs,
    ROUND((emails_processed * 0.5 * 25.0) - (emails_processed * 0.005), 2) as net_savings
FROM daily_stats
ORDER BY date DESC;
```

## 🎯 Business Intelligence

### ROI Calculations
- **Time Saved**: 0.5 hours per email processed
- **Cost Savings**: $25/hour × time saved
- **AI Costs**: $0.005 per email
- **Net Savings**: Cost savings - AI costs
- **ROI**: (Net savings / AI costs) × 100

### Performance Metrics
- **Processing Efficiency**: <1000ms = High, <2000ms = Medium, >2000ms = Low
- **Confidence Thresholds**: >90% = Very High, >80% = High, >70% = Medium
- **Response Time SLAs**: Critical=2h, High=8h, Medium=24h, Low=72h

### Alerting Queries
```sql
-- High-priority emails requiring attention
SELECT 
    tracking_number,
    sender,
    subject,
    category,
    priority,
    response_due,
    EXTRACT(HOUR FROM (response_due - CURRENT_TIMESTAMP())) as hours_until_due
FROM `project.email_analytics.email_processing`
WHERE priority IN ('CRITICAL', 'HIGH')
  AND response_due > CURRENT_TIMESTAMP()
ORDER BY priority, response_due;
```

## 🔧 Configuration

### Environment Variables
```bash
# Required
GOOGLE_CLOUD_PROJECT=your-project-id

# Optional
BIGQUERY_DATASET=email_analytics
VERTEX_AI_LOCATION=us-central1
```

### Service Account Permissions
Your service account needs these BigQuery permissions:
- `bigquery.datasets.create`
- `bigquery.tables.create`
- `bigquery.tables.getData`
- `bigquery.tables.updateData`
- `bigquery.jobs.create`

## 📈 Monitoring and Alerts

### Key Performance Indicators (KPIs)
1. **Processing Volume**: Emails processed per day
2. **Processing Speed**: Average processing time
3. **Classification Accuracy**: Average confidence score
4. **ROI**: Return on investment percentage
5. **SLA Compliance**: Response time adherence

### Alert Conditions
- **High Processing Time**: >2000ms average
- **Low Confidence**: <70% average
- **High Volume**: >1000 emails/day
- **SLA Breach**: Response time exceeded

### Dashboard Queries
Use the provided SQL queries in `scripts/analytics_queries.sql` to create:
- Real-time processing dashboards
- Historical trend analysis
- ROI and cost tracking
- Performance monitoring
- Business intelligence reports

## 🛠️ Troubleshooting

### Common Issues

#### 1. BigQuery Connection Failed
```bash
# Check authentication
gcloud auth application-default login

# Verify project ID
echo $GOOGLE_CLOUD_PROJECT

# Test connection
python -c "from google.cloud import bigquery; print('Connected')"
```

#### 2. Permission Denied
```bash
# Grant BigQuery permissions to service account
gcloud projects add-iam-policy-binding PROJECT_ID \
    --member="serviceAccount:SERVICE_ACCOUNT_EMAIL" \
    --role="roles/bigquery.dataEditor"
```

#### 3. Dataset Not Found
```bash
# Create dataset manually
bq mk --dataset PROJECT_ID:email_analytics
```

### Debug Mode
```python
# Enable debug logging
import logging
logging.getLogger('google.cloud.bigquery').setLevel(logging.DEBUG)
```

## 💰 Cost Optimization

### BigQuery Pricing
- **Storage**: $0.02 per GB per month
- **Queries**: $5 per TB processed
- **Streaming Inserts**: $0.01 per 200MB

### Cost Optimization Tips
1. **Partition Tables**: Use date partitioning for `email_processing`
2. **Query Optimization**: Use WHERE clauses to limit data scanned
3. **Data Retention**: Set up automatic data deletion for old records
4. **Monitoring**: Track query costs and optimize expensive queries

### Example Cost Calculation
```
Monthly Costs (1,000 emails/day):
- Storage: ~$1/month (30GB)
- Queries: ~$2/month (400GB scanned)
- Streaming: ~$1/month (6GB inserted)
Total: ~$4/month
```

## 🚀 Production Deployment

### 1. Production Setup
```bash
# Set production project
export GOOGLE_CLOUD_PROJECT="production-project"

# Run setup
python scripts/setup_bigquery.py
```

### 2. Monitoring Setup
- Set up BigQuery monitoring dashboards
- Configure alerts for performance issues
- Monitor costs and usage

### 3. Data Governance
- Implement data retention policies
- Set up access controls
- Monitor data quality

## 📚 Additional Resources

- [BigQuery Documentation](https://cloud.google.com/bigquery/docs)
- [BigQuery SQL Reference](https://cloud.google.com/bigquery/docs/reference/standard-sql)
- [BigQuery Pricing](https://cloud.google.com/bigquery/pricing)
- [Analytics Queries](scripts/analytics_queries.sql)

---

**Next Steps**: After setting up BigQuery, you can proceed to implement the web dashboard for real-time monitoring and analytics visualization.
