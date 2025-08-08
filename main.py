# pyright: reportUnknownMemberType=false, reportOptionalMemberAccess=false
import argparse
import os
import sys
from typing import cast

from dotenv import load_dotenv
from google import genai
from google.genai import Client, types

from call_function import available_functions, call_function
from config import MAX_ITERATIONS, SYSTEM_PROMPT


def get_client():
    _ = load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is not set.")
    return genai.Client(api_key=api_key)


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


def call_model(
    client: Client, messages: list[types.Content], isVerbose: bool = False
) -> tuple[str | None, int, int]:
    res = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=messages,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT, tools=[available_functions]
        ),
    )

    prompt_tokens = res.usage_metadata.prompt_token_count or 0
    res_tokens = res.usage_metadata.candidates_token_count or 0

    if res.candidates:
        for candidate in res.candidates:
            messages.append(candidate.content) if candidate.content else None

    if not res.function_calls:
        return res.text, prompt_tokens, res_tokens

    function_responses: list[types.Part] = []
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

    messages.append(
        types.Content(
            role="tool",
            parts=function_responses,
        )
    )
    return None, prompt_tokens, res_tokens


def main():
    client = get_client()

    args = parse_args()
    isVerbose = cast(bool, args.verbose)
    user_prompt = cast(str, args.prompt)

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]
    total_prompt_tokens = 0
    total_res_tokens = 0
    iterations = 0

    for iterations in range(MAX_ITERATIONS):
        try:
            final_response, prompt_tokens, res_tokens = call_model(
                client, messages, isVerbose
            )
            total_prompt_tokens += prompt_tokens
            total_res_tokens += res_tokens
            if final_response:
                print("Final response:")
                print(final_response)
                break
        except Exception as e:
            print(f"An error occurred in call_model: {e}")
            sys.exit(1)

    if iterations >= MAX_ITERATIONS:
        print(
            f"Maximum iterations ({MAX_ITERATIONS}) reached without a final response."
        )
        sys.exit(1)

    if isVerbose:
        print(f"User prompt: {user_prompt}")
        print(f"Prompt tokens: {total_prompt_tokens}")
        print(f"Response tokens: {total_res_tokens}")


if __name__ == "__main__":
    main()
