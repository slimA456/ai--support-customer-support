import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

# Locate and load the .env file
env_path = Path(__file__).resolve().parent / ".env"

load_dotenv(env_path)

# Retrieve API key
api_key = os.getenv("GROQ_API_KEY")

# Select AI model directly for testing
model = "openai/gpt-oss-120b"

# Validate API key
if not api_key:
    raise ValueError("GROQ_API_KEY is missing")

print("API key loaded successfully")
print("Model:", model)

# Create Groq client
client = Groq(api_key=api_key)

# Send a message to the AI
completion = client.chat.completions.create(
    model=model,
    messages=[
        {
            "role": "system",
            "content": "You are a helpful customer support assistant."
        },
        {
            "role": "user",
            "content": "Hello, I want to track my order."
        }
    ]
)

# Display AI response
print("\nAI Response:")
print(completion.choices[0].message.content)