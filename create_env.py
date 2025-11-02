#!/usr/bin/env python3
"""
Create proper .env file with correct encoding
"""

def create_env_file():
    """Create .env file with proper UTF-8 encoding"""
    env_content = """GMAIL_CREDENTIALS=credentials.json
DEMO_EMAIL=devfest.email.demo@gmail.com
GOOGLE_CLOUD_PROJECT=devfest-demo-473414
VERTEX_AI_LOCATION=us-central1
BIGQUERY_DATASET=email_analytics
"""
    
    with open('.env', 'w', encoding='utf-8') as f:
        f.write(env_content)
    
    print("Created .env file with proper encoding")
    
    # Verify the file
    with open('.env', 'r', encoding='utf-8') as f:
        content = f.read()
        print("File content:")
        print(content)

if __name__ == "__main__":
    create_env_file()
