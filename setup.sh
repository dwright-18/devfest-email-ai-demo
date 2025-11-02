#!/bin/bash
# Universal Email AI Platform - Complete Setup Script

set -e  # Exit on error

echo "======================================================================"
echo "Universal Email AI Platform - Setup"
echo "======================================================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo -e "${RED}ERROR: gcloud CLI not found.${NC}"
    echo "Please install Google Cloud SDK first:"
    echo "https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# Check if python3 is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}ERROR: Python 3 not found.${NC}"
    echo "Please install Python 3.9 or higher"
    exit 1
fi

echo -e "${BLUE}Step 1: Project Configuration${NC}"
echo "======================================================================"

# Get project ID
echo ""
echo -e "${YELLOW}Enter your Google Cloud Project ID:${NC}"
read -p "Project ID: " PROJECT_ID

if [ -z "$PROJECT_ID" ]; then
    echo -e "${RED}ERROR: Project ID is required${NC}"
    exit 1
fi

echo ""
echo -e "${GREEN}✓ Using project: $PROJECT_ID${NC}"

# Set project
gcloud config set project $PROJECT_ID

echo ""
echo -e "${BLUE}Step 2: Enable Google Cloud APIs${NC}"
echo "======================================================================"
echo "Enabling required APIs (this may take 2-3 minutes)..."

gcloud services enable gmail.googleapis.com --quiet
gcloud services enable aiplatform.googleapis.com --quiet
gcloud services enable bigquery.googleapis.com --quiet
gcloud services enable secretmanager.googleapis.com --quiet
gcloud services enable cloudfunctions.googleapis.com --quiet
gcloud services enable cloudresourcemanager.googleapis.com --quiet

echo -e "${GREEN}✓ APIs enabled${NC}"

echo ""
echo -e "${BLUE}Step 3: Service Account Setup${NC}"
echo "======================================================================"

SERVICE_ACCOUNT_NAME="email-ai-demo"
SERVICE_ACCOUNT_EMAIL="${SERVICE_ACCOUNT_NAME}@${PROJECT_ID}.iam.gserviceaccount.com"

if gcloud iam service-accounts describe $SERVICE_ACCOUNT_EMAIL &> /dev/null; then
    echo -e "${YELLOW}Service account already exists${NC}"
else
    echo "Creating service account..."
    gcloud iam service-accounts create $SERVICE_ACCOUNT_NAME \
        --description="Universal Email AI Platform Service Account" \
        --display-name="Email AI Platform" \
        --quiet
    echo -e "${GREEN}✓ Service account created${NC}"
fi

echo ""
echo "Assigning IAM roles..."

ROLES=(
    "roles/aiplatform.user"
    "roles/bigquery.dataEditor"
    "roles/bigquery.jobUser"
    "roles/secretmanager.secretAccessor"
)

for ROLE in "${ROLES[@]}"; do
    gcloud projects add-iam-policy-binding $PROJECT_ID \
        --member="serviceAccount:${SERVICE_ACCOUNT_EMAIL}" \
        --role="$ROLE" \
        --quiet &> /dev/null
done

echo -e "${GREEN}✓ IAM roles assigned${NC}"

echo ""
echo "Creating service account key..."
KEY_FILE="service-account-key.json"

if [ -f "$KEY_FILE" ]; then
    echo -e "${YELLOW}Key file already exists${NC}"
    read -p "Overwrite? (y/n): " OVERWRITE
    if [ "$OVERWRITE" != "y" ]; then
        echo "Using existing key file"
    else
        rm $KEY_FILE
        gcloud iam service-accounts keys create $KEY_FILE \
            --iam-account=$SERVICE_ACCOUNT_EMAIL \
            --quiet
        echo -e "${GREEN}✓ Service account key created${NC}"
    fi
else
    gcloud iam service-accounts keys create $KEY_FILE \
        --iam-account=$SERVICE_ACCOUNT_EMAIL \
        --quiet
    echo -e "${GREEN}✓ Service account key created${NC}"
fi

echo ""
echo -e "${BLUE}Step 4: BigQuery Setup${NC}"
echo "======================================================================"

DATASET_NAME="email_analytics"
TABLE_NAME="email_processing"

echo "Creating BigQuery dataset..."
if bq ls -d $PROJECT_ID:$DATASET_NAME &> /dev/null; then
    echo -e "${YELLOW}Dataset already exists${NC}"
else
    bq mk --dataset \
        --description="Email AI Platform Analytics" \
        --location=US \
        $PROJECT_ID:$DATASET_NAME
    echo -e "${GREEN}✓ BigQuery dataset created${NC}"
fi

echo ""
echo "Creating BigQuery table..."
if bq show $PROJECT_ID:$DATASET_NAME.$TABLE_NAME &> /dev/null; then
    echo -e "${YELLOW}Table already exists${NC}"
else
    bq mk --table $PROJECT_ID:$DATASET_NAME.$TABLE_NAME \
        timestamp:TIMESTAMP,tracking_id:STRING,category:STRING,priority:STRING,confidence_score:FLOAT64,processing_time_ms:INTEGER,sender_domain:STRING,actions_taken:STRING,response_time_hours:FLOAT64
    echo -e "${GREEN}✓ BigQuery table created${NC}"
fi

echo ""
echo -e "${BLUE}Step 5: Environment Configuration${NC}"
echo "======================================================================"

echo "Creating .env file..."
cat > .env << EOF
# Google Cloud Configuration
GOOGLE_CLOUD_PROJECT=$PROJECT_ID
GOOGLE_APPLICATION_CREDENTIALS=$(pwd)/$KEY_FILE
VERTEX_AI_LOCATION=us-central1
VERTEX_AI_MODEL=text-bison@002

# BigQuery Configuration
BIGQUERY_DATASET=$DATASET_NAME
BIGQUERY_TABLE=$TABLE_NAME

# Demo Mode
DEMO_MODE=true

# Logging
LOG_LEVEL=INFO

# Integration Toggles
SLACK_ENABLED=false
TEAMS_ENABLED=false
CRM_ENABLED=false
EOF

echo -e "${GREEN}✓ .env file created${NC}"

echo ""
echo -e "${BLUE}Step 6: Python Dependencies${NC}"
echo "======================================================================"

if [ ! -f "requirements.txt" ]; then
    echo -e "${RED}ERROR: requirements.txt not found${NC}"
    exit 1
fi

echo "Installing Python dependencies..."
python3 -m pip install --upgrade pip --quiet
python3 -m pip install -r requirements.txt --quiet

echo -e "${GREEN}✓ Python dependencies installed${NC}"

echo ""
echo "======================================================================"
echo -e "${GREEN}✓ Setup Complete!${NC}"
echo "======================================================================"
echo ""
echo "Next Steps:"
echo ""
echo "1. Set up Gmail OAuth credentials:"
echo "   - Go to Google Cloud Console > APIs & Services > Credentials"
echo "   - Create OAuth 2.0 Client ID (Desktop Application)"
echo "   - Download JSON and save as 'credentials.json'"
echo ""
echo "2. Run Gmail OAuth setup:"
echo "   ${BLUE}python3 scripts/gmail_oauth_setup.py${NC}"
echo ""
echo "3. Verify your setup:"
echo "   ${BLUE}python3 scripts/verify_setup.py${NC}"
echo ""
echo "4. Run the demo:"
echo "   ${BLUE}python3 run_demo.py${NC}"
echo ""
echo "5. (Optional) Start the dashboard:"
echo "   ${BLUE}cd dashboard && python3 app.py${NC}"
echo ""
echo "======================================================================"
echo "Project Details:"
echo "  Project ID: $PROJECT_ID"
echo "  Service Account: $SERVICE_ACCOUNT_EMAIL"
echo "  Key File: $KEY_FILE"
echo "  BigQuery Dataset: $PROJECT_ID:$DATASET_NAME"
echo "======================================================================"
echo ""