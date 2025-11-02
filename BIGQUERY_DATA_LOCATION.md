# BigQuery Data Storage Location

## 📍 Exact Storage Locations

All email processing data is stored in BigQuery with the following structure:

### **Project ID**
- Default: `devfest-demo-473414`
- Can be overridden with `GOOGLE_CLOUD_PROJECT` environment variable
- Used when creating `EmailProcessor(project_id=...)`

### **Dataset ID**
- Default: `email_analytics`
- Location: `US` (United States)
- Created automatically when tables are initialized

### **Full Dataset Path**
```
devfest-demo-473414.email_analytics
```

---

## 📊 Tables Created

The system creates 4 tables in the `email_analytics` dataset:

### 1. **`email_processing`** - Main Processing Data
**Full Table ID:**
```
devfest-demo-473414.email_analytics.email_processing
```

**What it stores:**
- All processed email records
- One row per processed email
- Partitioned by day (on `timestamp` field)

**Columns:**
- `timestamp` (TIMESTAMP, REQUIRED) - When email was processed
- `message_id` (STRING, REQUIRED) - Gmail message ID
- `thread_id` (STRING, REQUIRED) - Gmail thread ID
- `sender` (STRING, REQUIRED) - Email sender address
- `subject` (STRING, NULLABLE) - Email subject (truncated to 500 chars)
- `category` (STRING, REQUIRED) - Classification category
- `priority` (STRING, REQUIRED) - Priority level (CRITICAL, HIGH, MEDIUM, LOW)
- `confidence` (FLOAT, REQUIRED) - Classification confidence (0.0-1.0)
- `tracking_number` (STRING, REQUIRED) - Unique tracking number
- `processing_time_ms` (INTEGER, REQUIRED) - Processing time in milliseconds
- `response_due` (TIMESTAMP, REQUIRED) - Response deadline
- `actions_taken` (STRING, REPEATED) - Array of actions performed
- `classification_method` (STRING, REQUIRED) - How email was classified
- `ai_model` (STRING, NULLABLE) - AI model used (if any)
- `keywords_matched` (STRING, REPEATED) - Array of matched keywords

**This is where your email data is stored!**

---

### 2. **`category_analytics`** - Category Aggregations
**Full Table ID:**
```
devfest-demo-473414.email_analytics.category_analytics
```

**What it stores:**
- Daily category summaries
- Aggregated statistics by category

**Columns:**
- `date` (DATE, REQUIRED)
- `category` (STRING, REQUIRED)
- `count` (INTEGER, REQUIRED)
- `avg_confidence` (FLOAT, REQUIRED)
- `avg_processing_time_ms` (FLOAT, REQUIRED)
- `priority_distribution` (STRING, REQUIRED)

---

### 3. **`performance_metrics`** - System Performance
**Full Table ID:**
```
devfest-demo-473414.email_analytics.performance_metrics
```

**What it stores:**
- System performance metrics
- Processing efficiency data

**Columns:**
- `timestamp` (TIMESTAMP, REQUIRED)
- `metric_name` (STRING, REQUIRED)
- `metric_value` (FLOAT, REQUIRED)
- `metric_unit` (STRING, REQUIRED)
- `tags` (STRING, REPEATED)

---

### 4. **`roi_analytics`** - ROI Calculations
**Full Table ID:**
```
devfest-demo-473414.email_analytics.roi_analytics
```

**What it stores:**
- Daily ROI calculations
- Cost savings and efficiency metrics

**Columns:**
- `date` (DATE, REQUIRED)
- `emails_processed` (INTEGER, REQUIRED)
- `time_saved_hours` (FLOAT, REQUIRED)
- `cost_savings` (FLOAT, REQUIRED)
- `ai_costs` (FLOAT, REQUIRED)
- `net_savings` (FLOAT, REQUIRED)
- `roi_percentage` (FLOAT, REQUIRED)

---

## 🔍 How to Access Your Data

### **Option 1: BigQuery Console**
1. Go to: https://console.cloud.google.com/bigquery
2. Select project: `devfest-demo-473414`
3. Navigate to: `email_analytics` dataset
4. Click on table: `email_processing`

### **Option 2: SQL Queries**

**Query all emails:**
```sql
SELECT *
FROM `devfest-demo-473414.email_analytics.email_processing`
ORDER BY timestamp DESC
LIMIT 100
```

**Count total emails:**
```sql
SELECT COUNT(*) as total_emails
FROM `devfest-demo-473414.email_analytics.email_processing`
```

**Get emails by category:**
```sql
SELECT 
  category,
  COUNT(*) as count,
  AVG(confidence) as avg_confidence
FROM `devfest-demo-473414.email_analytics.email_processing`
GROUP BY category
ORDER BY count DESC
```

**Get recent emails:**
```sql
SELECT 
  timestamp,
  tracking_number,
  category,
  priority,
  sender,
  subject
FROM `devfest-demo-473414.email_analytics.email_processing`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
ORDER BY timestamp DESC
```

### **Option 3: Python Script**

```python
from google.cloud import bigquery

client = bigquery.Client(project="devfest-demo-473414")

query = """
SELECT *
FROM `devfest-demo-473414.email_analytics.email_processing`
ORDER BY timestamp DESC
LIMIT 10
"""

results = client.query(query).result()
for row in results:
    print(f"{row.tracking_number} | {row.category} | {row.subject}")
```

---

## 📋 Project ID Configuration

The project ID is determined in this order:

1. **Explicit parameter:** `EmailProcessor(project_id="your-project")`
2. **Environment variable:** `GOOGLE_CLOUD_PROJECT`
3. **Default:** `devfest-demo-473414`

**To use a different project:**
```bash
export GOOGLE_CLOUD_PROJECT=your-project-id
```

Or in Python:
```python
processor = EmailProcessor(project_id="your-project-id")
```

---

## 🌍 Dataset Location

- **Location:** `US` (United States)
- **Cannot be changed** after dataset creation
- **Affects:** Query performance and data residency

---

## 📈 Data Partitioning

The `email_processing` table is **partitioned by day** on the `timestamp` field:

- **Benefits:**
  - Faster queries when filtering by date
  - Lower query costs
  - Automatic partition management

- **Example query using partition:**
```sql
SELECT *
FROM `devfest-demo-473414.email_analytics.email_processing`
WHERE DATE(timestamp) = '2025-01-15'  -- Only scans one partition
```

---

## ⏱️ Data Availability

**Streaming Insert Delay:**
- Data is inserted via streaming inserts
- Available for queries within **1-10 seconds** after insertion
- Check logs for: `✅ Successfully logged email processing data to BigQuery`

**If data doesn't appear immediately:**
1. Wait 10 seconds
2. Refresh the query
3. Check logs for insertion errors

---

## 🔐 Access Permissions

To access data, you need:

1. **BigQuery Data Viewer** role - to read data
2. **BigQuery Job User** role - to run queries
3. **BigQuery Data Editor** role - to insert data

**Check permissions:**
```bash
gcloud projects get-iam-policy devfest-demo-473414
```

---

## 📍 Quick Reference

**Main Data Table:**
```
Project: devfest-demo-473414
Dataset: email_analytics
Table: email_processing
Full Path: devfest-demo-473414.email_analytics.email_processing
```

**In BigQuery Console:**
```
Navigate to: devfest-demo-473414 → email_analytics → email_processing
```

**Direct Query:**
```sql
SELECT * FROM `devfest-demo-473414.email_analytics.email_processing`
```

