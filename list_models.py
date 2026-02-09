from google import genai

GEMINI_API_KEY = "AIzaSyAqvPM4JnOUzN79gPW2lsVpyAdNgOjLqwQ"
client = genai.Client(api_key=GEMINI_API_KEY)

print("Available models:")
for model in client.models.list():
    print(f"- {model.name}")
    if hasattr(model, 'supported_generation_methods'):
        print(f"  Methods: {model.supported_generation_methods}")
