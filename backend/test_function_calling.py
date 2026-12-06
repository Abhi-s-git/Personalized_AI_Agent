import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL_NAME = "gemini-3.5-flash-lite"


# Define available tools

open_website = types.FunctionDeclaration(
    name="open_website",
    description="Opens a website in the user's browser.",
    parameters={
        "type": "OBJECT",
        "properties": {
            "url": {
                "type": "STRING",
                "description": "The complete website URL."
            }
        },
        "required": ["url"]
    }
)


search_web = types.FunctionDeclaration(
    name="search_web",
    description="Searches the internet using Brave Search.",
    parameters={
        "type": "OBJECT",
        "properties": {
            "query": {
                "type": "STRING",
                "description": "The search query."
            }
        },
        "required": ["query"]
    }
)


tools = types.Tool(
    function_declarations=[
        open_website,
        search_web
    ]
)


config = types.GenerateContentConfig(
    tools=[tools],
    temperature=0.1,
    system_instruction=(
        "You are Agent Charlie, a personal AI assistant. "
        "Use the available tools whenever the user requests "
        "an action that requires them. "
        "For ordinary questions, respond normally. "
        "Never claim that a tool has been executed "
        "unless you receive its execution result."
    )
)


while True:

    command = input("\nYou: ").strip()

    if command.lower() == "exit":
        break

    if not command:
        continue

    try:

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=command,
            config=config
        )

        if response.function_calls:

            for function_call in response.function_calls:

                print("\nGemini selected a tool!")

                print("Tool Name:", function_call.name)

                print("Arguments:", function_call.args)

        else:

            print("\nCharlie:", response.text)

    except Exception as error:

        print("Error:", error)