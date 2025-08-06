# pyright: reportUnknownMemberType=false, reportOptionalMemberAccess=false
import argparse
import os
from typing import cast

from dotenv import load_dotenv
from google import genai
from google.genai import types

from call_function import available_functions, call_function
from config import SYSTEM_PROMPT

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
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT, tools=[available_functions]
        ),
    )

    if not res.function_calls:
        return print(res.text)

    function_responses = []
    for fc in res.function_calls:
        function_call_result = call_function(fc, verbose=isVerbose)
        if (
            not function_call_result.parts
            or not function_call_result.parts[0].function_response
        ):
            raise Exception(f"Function {fc.name} returned no response.")
        if isVerbose:
            print(f"-> {function_call_result.parts[0].function_response.response}")
        function_responses.append(function_call_result.parts[0])

    if not function_responses:
        raise Exception("No function responses received, exiting.")

    if isVerbose:
        print(f"User prompt: {user_prompt}")
        print(f"Prompt tokens: {res.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {res.usage_metadata.candidates_token_count}")


if __name__ == "__main__":
    main()
