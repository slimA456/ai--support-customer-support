import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv(".env")

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

completion = client.chat.completions.create(
    model=os.getenv("GROQ_MODEL"),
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

print(completion.choices[0].message.content)