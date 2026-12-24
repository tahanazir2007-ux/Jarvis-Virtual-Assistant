import os  # Read the API key from the environment.
from pathlib import Path  # Find psw.env beside this file.

from dotenv import load_dotenv  # Load environment variables from a file.
from openai import OpenAI  # Create the OpenAI API client.


client: OpenAI | None = None  # Create the OpenAI client only when an AI request is made.


def ask_jarvis(prompt: str) -> str:  # Send a prompt and return Jarvis's answer.
    global client  # Keep one client for the lifetime of the program.
    if client is None:  # Delay key validation until OpenAI is actually needed.
        load_dotenv(Path(__file__).with_name("psw.env"))  # Load this project's API key.
        api_key = os.getenv("OPENAI_API_KEY") or os.getenv("openai_api_key")  # Read either key spelling.
        if not api_key:  # Report a helpful error when the key is missing.
            raise RuntimeError(
                "openai_api_key was not found. Add it to the adjacent psw.env file."
            )
        client = OpenAI(api_key=api_key)  # Prepare the client for API requests.

    completion = client.chat.completions.create(
        model="gpt-4o",  # Select the chat model.
        messages=[  # Provide Jarvis's role and the user's prompt.
            {
                "role": "system",  # Set the assistant's behavior.
                "content": (
                    "You are Jarvis, a virtual assistant skilled at general tasks, "
                    "like Alexa and Google Assistant."
                ),
            },
            {"role": "user", "content": prompt},  # Send the user's request.
        ],
    )
    return completion.choices[0].message.content or ""  # Return text, or an empty string.


if __name__ == "__main__":  # Run an interactive prompt when this file starts directly.
    prompt = input("Ask Jarvis: ").strip()  # Read and clean the typed prompt.
    if prompt:  # Check that the user entered text.
        print(ask_jarvis(prompt))  # Print Jarvis's answer.
    else:  # Handle an empty prompt.
        print("Please enter a question for Jarvis.")  # Ask for a question.
