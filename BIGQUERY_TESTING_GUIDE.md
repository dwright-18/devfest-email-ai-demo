# BigQuery Testing Guide

## 🧪 How to Test BigQuery API

This guide provides multiple ways to test if your BigQuery API is working correctly.

## 🚀 Quick Tests

### 1. **Fastest Test** (30 seconds)
```bash
python quick_bigquery_test.py
```
This runs a basic connection test and tells you if BigQuery is working.

### 2. **Authentication Test** (1 minute)
```bash
python test_auth.py
```
This checks your Google Cloud authentication and permissions.

### 3. **Full Connection Test** (2 minutes)
```bash
python test_bigquery_connection.py
```
This runs comprehensive tests including permissions and query execution.

## 🔧 Manual Testing

### Test 1: Check Environment
```bash
# Check if project ID is set
echo $GOOGLE_CLOUD_PROJECT

# If not set, set it
export GOOGLE_CLOUD_PROJECT="devfest-demo-473414"
```

### Test 2: Check Authentication
```bash
# Check if you're authenticated
gcloud auth list

# If not authenticated, login
gcloud auth application-default login
```

### Test 3: Test BigQuery Access
```bash
# Test BigQuery access via command line
bq ls

# If that works, try creating a test dataset
bq mk test_dataset
bq rm test_dataset
```

### Test 4: Python Test
```python
# Quick Python test
python -c "
from google.cloud import bigquery
client = bigquery.Client()
print('BigQuery working!')
print(f'Project: {client.project}')
"
```

## 🐛 Troubleshooting

### Common Issues and Solutions

#### 1. **"Authentication failed"**
```bash
# Solution: Login to Google Cloud
gcloud auth application-default login
```

#### 2. **"Project not found"**
```bash
# Solution: Set correct project ID
export GOOGLE_CLOUD_PROJECT="devfest-demo-473414"
```

#### 3. **"Permission denied"**
```bash
# Solution: Grant BigQuery permissions
gcloud projects add-iam-policy-binding devfest-demo-473414 \
    --member="user:devfest.email.demo@gmail.com" \
    --role="roles/bigquery.dataEditor"
```

#### 4. **"BigQuery API not enabled"**
```bash
# Solution: Enable BigQuery API
gcloud services enable bigquery.googleapis.com
```

#### 5. **"Module not found"**
```bash
# Solution: Install BigQuery library
pip install google-cloud-bigquery
```

## 📊 Test Results Interpretation

### ✅ **All Tests Pass**
```
🎉 BigQuery is working!
You can now run:
  python scripts/setup_bigquery.py
  python run_demo.py
```

### ⚠️ **Partial Success**
```
⚠️  BigQuery API is partially working.
Some features may not work correctly.
```
- Check permissions
- Verify project settings
- Try running setup anyway

### ❌ **Tests Fail**
```
❌ BigQuery API is not working properly.
Check your authentication and permissions.
```
- Run authentication steps
- Check project ID
- Verify API is enabled

## 🔍 Detailed Testing

### Test BigQuery Service
```bash
# Test our BigQuery service
python test_bigquery_integration.py
```

### Test Email Processing
```bash
# Test email processing with BigQuery
python run_demo.py
```

### Test Analytics
```bash
# Test analytics engine
python -c "
from src.analytics import AnalyticsEngine
analytics = AnalyticsEngine()
print('Analytics working!' if analytics.test_connection() else 'Analytics failed')
"
```

## 📈 What Each Test Checks

### `quick_bigquery_test.py`
- ✅ Project ID configuration
- ✅ BigQuery library import
- ✅ Client creation
- ✅ Basic connection

### `test_auth.py`
- ✅ Environment variables
- ✅ Google Cloud authentication
- ✅ BigQuery authentication
- ✅ Gmail API authentication

### `test_bigquery_connection.py`
- ✅ All of the above
- ✅ Dataset listing
- ✅ Permission testing
- ✅ Query execution
- ✅ Our service integration

## 🎯 Expected Results

### Successful Test Output
```
🚀 Quick BigQuery Test
========================================
✅ Project ID: devfest-demo-473414
✅ BigQuery library imported
✅ BigQuery client created
✅ Connection successful! Found 3 datasets

🎉 BigQuery is working!
```

### Failed Test Output
```
🚀 Quick BigQuery Test
========================================
✅ Project ID: devfest-demo-473414
✅ BigQuery library imported
❌ Client creation failed: 403 Forbidden

❌ BigQuery is not working
Check authentication and permissions
```

## 🚀 Next Steps After Testing

### If Tests Pass:
1. **Setup BigQuery**: `python scripts/setup_bigquery.py`
2. **Test Integration**: `python test_bigquery_integration.py`
3. **Run Demo**: `python run_demo.py`
4. **Check Data**: Visit [BigQuery Console](https://console.cloud.google.com/bigquery)

### If Tests Fail:
1. **Check Authentication**: `gcloud auth application-default login`
2. **Verify Project**: `gcloud config get-value project`
3. **Enable APIs**: `gcloud services enable bigquery.googleapis.com`
4. **Check Permissions**: Ensure you have BigQuery access

## 💡 Pro Tips

### Quick Debug Commands
```bash
# Check current project
gcloud config get-value project

# List authenticated accounts
gcloud auth list

# Test BigQuery access
bq query --use_legacy_sql=false "SELECT 1 as test"

# Check API status
gcloud services list --enabled --filter="name:bigquery"
```

### Environment Setup
```bash
# Set project ID
export GOOGLE_CLOUD_PROJECT="devfest-demo-473414"

# Add to .env file
echo "GOOGLE_CLOUD_PROJECT=devfest-demo-473414" >> .env
```

### Verify Setup
```bash
# Run all tests
python quick_bigquery_test.py && \
python test_auth.py && \
python test_bigquery_connection.py
```

---

**Remember**: If any test fails, check the troubleshooting section above. Most issues are related to authentication or permissions.
