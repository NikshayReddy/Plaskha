from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))

print("Listing models...")
try:
    for model in client.models.list():
        print(model.name)
except Exception as e:
    print(f"Error listing models: {e}")

print("\nTesting generation with 'gemini-1.5-flash'...")
try:
    response = client.models.generate_content(
        model='gemini-1.5-flash',
        contents='Hello, are you working?'
    )
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error generating content: {e}")
