import os
import anthropic
from dotenv import load_dotenv

# Load environment variables from the backend directory
load_dotenv("synthai/backend/.env")

def test_models():
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("Error: ANTHROPIC_API_KEY not found in .env")
        return

    client = anthropic.Anthropic(api_key=api_key)
    
    print("Testing Anthropic models availability...\n")
    try:
        # Attempt to list models
        models = client.models.list()
        print("Available Models:")
        for model in models.data:
            print(f"- {model.id} (Created: {model.created_at})")
    except Exception as e:
        print(f"Error listing models: {e}")
        
        # Fallback: Try a simple message with a common model to verify key
        print("\nAttempting verification with claude-3-5-sonnet-20240620...")
        try:
            client.messages.create(
                model="claude-3-5-sonnet-20240620",
                max_tokens=10,
                messages=[{"role": "user", "content": "hi"}]
            )
            print("Success: Key is valid for claude-3-5-sonnet-20240620")
        except Exception as e2:
            print(f"Failed verification: {e2}")

if __name__ == "__main__":
    test_models()