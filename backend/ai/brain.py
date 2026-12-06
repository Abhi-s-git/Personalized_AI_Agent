import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from ai.prompts import SYSTEM_PROMPT


load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing from .env")


client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-3.5-flash-lite"

MAX_HISTORY_MESSAGES = 20


async def generate_response(
    user_message: str,
    history: list | None = None
):

    try:

        contents = []

        # Include previous conversation messages

        for message in (history or [])[-MAX_HISTORY_MESSAGES:]:

            role = (
                "model"
                if message["role"] == "assistant"
                else "user"
            )

            contents.append(
                types.Content(
                    role=role,
                    parts=[
                        types.Part.from_text(
                            text=message["content"]
                        )
                    ]
                )
            )

        # Include the latest user message

        contents.append(
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(
                        text=user_message
                    )
                ]
            )
        )

        response = await client.aio.models.generate_content(
            model=MODEL_NAME,
            contents=contents,
            config={
                "system_instruction": SYSTEM_PROMPT,
                "temperature": 0.7,
            },
        )

        if not response.text:
            raise RuntimeError(
                "Gemini returned an empty response."
            )

        return response.text

    except Exception as error:

        print(
            f"Gemini API Error: {type(error).__name__}"
        )

        raise RuntimeError(
            "Charlie could not generate a response."
        ) from error