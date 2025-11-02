import vertexai
from vertexai.language_models import TextGenerationModel
import os

def test_vertex_ai_api():
    try:
        project_id = os.getenv('GOOGLE_CLOUD_PROJECT')
        location = 'us-central1'
        
        # Initialize Vertex AI
        vertexai.init(project=project_id, location=location)
        
        # Load model
        model = TextGenerationModel.from_pretrained("text-bison@002")
        
        # Test prediction
        response = model.predict(
            "Test classification: This is a sales inquiry email",
            max_output_tokens=50,
            temperature=0.1
        )
        
        print("✅ AI Platform API test successful")
        print(f"Response: {response.text[:100]}...")
        return True
        
    except Exception as e:
        print(f"❌ AI Platform API test failed: {e}")
        return False

if __name__ == "__main__":
    test_vertex_ai_api()