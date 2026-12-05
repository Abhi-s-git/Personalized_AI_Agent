import os

from dotenv import load_dotenv
from google import genai

from ai.prompts import SYSTEM_PROMPT


# Load environment variables
load_dotenv()

# Retrieve Gemini API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing from .env")


# Initialize Gemini client
client = genai.Client(api_key=api_key)


# Select Gemini model
MODEL_NAME = "gemini-3.5-flash-lite"


async def generate_response(user_message: str):

    try:

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=user_message,
            config={
                "system_instruction": SYSTEM_PROMPT,
                "temperature": 0.7,
            },
        )

        return response.text

    except Exception as error:

        print(f"Gemini API Error: {error}")

        return (
            "I'm having trouble processing your request right now. "
            "Please try again."
        )