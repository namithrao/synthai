try:
    from google.genai import GenerativeModel
    print("Successfully imported GenerativeModel from google.genai")
except ImportError:
    print("Failed to import GenerativeModel from google.genai")

try:
    from google.genai.models import GenerativeModel
    print("Successfully imported GenerativeModel from google.genai.models")
except ImportError:
    print("Failed to import GenerativeModel from google.genai.models")
