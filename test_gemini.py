import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

print("Sending request...")

interaction = client.interactions.create(
    model="gemini-3.8-flash",
    input="Reply with exactly: Hello Andrew"
)

print("Response received!")
print(interaction.output_text)