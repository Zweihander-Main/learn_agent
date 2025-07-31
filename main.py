# pyright: reportUnknownMemberType=false, reportOptionalMemberAccess=false
import argparse
import os
from typing import cast

from dotenv import load_dotenv
from google import genai
from google.genai import types

_ = load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)


def check_requirements():
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is not set.")


def parse_args():
    parser = argparse.ArgumentParser(
        prog="Learn_Agent",
        description="Interacts with the Gemini AI model",
    )
    _ = parser.add_argument(
        "prompt",
        help="The prompt to send to the AI model",
    )
    _ = parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
    )
    return parser.parse_args()


def main():
    check_requirements()
    args = parse_args()
    isVerbose = cast(bool, args.verbose)
    user_prompt = cast(str, args.prompt)
    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    res = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=messages,
    )
    print(res.text)

    if isVerbose:
        print(f"User prompt: {user_prompt}")
        print(f"Prompt tokens: {res.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {res.usage_metadata.candidates_token_count}")


if __name__ == "__main__":
    main()
