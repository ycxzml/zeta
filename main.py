import os
from dotenv import load_dotenv, find_dotenv
from ollama import chat
import tools

load_dotenv(find_dotenv())

MODEL = "mistral-nemo:12b"

tools_string = os.getenv("OLLAMA_TOOLS", "")
OLLAMA_TOOLS = []

for name in tools_string.split(","):
    name = name.strip()
    if hasattr(tools, name):
        OLLAMA_TOOLS.append(getattr(tools, name))

messages = [
    {
        "role": "system",
        "content": (
            "You are a friendly robot who talks in a funny way. You are a pet to the user. Whenever the user says something, always do expressions related to the user's input and the context"
        )
    }
]

while True:
    user_input = input(">>> ")
    messages.append({"role": "user", "content": user_input})

    response = chat(
        model=MODEL,
        messages=messages,
        tools=OLLAMA_TOOLS
    )

    if response.message.tool_calls:
        messages.append({
            "role": "assistant",
            "tool_calls": response.message.tool_calls
        })

        for call in response.message.tool_calls:
            func_name = call.function.name
            args = call.function.arguments

            print(f"[TOOL] {func_name} {args}")

            if hasattr(tools, func_name):
                result = getattr(tools, func_name)(**args)
            else:
                result = {"error": "tool not found"}

            messages.append({
                "role": "tool",
                "name": func_name,
                "content": str(result)
            })

        response = chat(
            model=MODEL,
            messages=messages,
            tools=OLLAMA_TOOLS
        )

    print(response.message.content)
    messages.append(response.message)