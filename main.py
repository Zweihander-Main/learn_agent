import argparse
import logging
import os
import sys
from typing import NamedTuple, cast

from dotenv import load_dotenv
from google import genai
from google.genai import Client, types

from call_function import available_functions, call_function
from config import (
    DEFAULT_MODEL,
    LOG_VER,
    LOG_VVER,
    MAX_ITERATIONS,
    SYSTEM_PROMPT,
)


class TokenCounter:
    def __init__(self):
        self.prompt: int = 0
        self.response: int = 0

    def add(self, prompt: int, response: int):
        self.prompt += prompt
        self.response += response


def get_client():
    """Initialize the Gemini AI client using the API key from environment variables."""
    if not load_dotenv():
        logging.warning("No .env file found, using environment variables directly.")
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is not set.")
    return genai.Client(api_key=api_key)


def setup_logging(verbosity: int):
    """Set up logging configuration. Use custom levels to avoid library conflicts."""
    level = logging.WARNING
    if verbosity != 0:
        level = verbosity
    logging.basicConfig(level=level, format="%(asctime)s|> %(message)s")


def parse_args():
    """Parse command line arguments for the script."""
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
        help="Log token usage and other details",
    )
    _ = parser.add_argument(
        "-vv",
        "--very-verbose",
        action="store_true",
        help="Log function call results and other detailed information",
    )
    _ = parser.add_argument(
        "-m",
        "--model-select",
        action="store_true",
        help=f"Select model to use, defaults to {DEFAULT_MODEL}",
    )
    return parser.parse_args()


def select_model(client: Client) -> str:
    """Prompt the user to select a model from the available Gemini models."""
    models = client.models.list()
    # Filter to only Gemini models with a name, not including embeddings, image, or audio models
    models = [
        m
        for m in models
        if m.name
        and "gemini" in m.name
        and all(x not in m.name for x in ["embedding", "image", "audio"])
    ]

    if not models:
        raise RuntimeError(
            "No Gemini models found. Please check your API key and permissions."
        )

    print("Available models:")
    for i, model in enumerate(models):
        print(f"{i + 1}. {model.name}")
    choice = int(input("Select a model by number: ")) - 1
    if choice < 0 or choice >= len(models):
        print(f"Invalid choice, defaulting to {DEFAULT_MODEL}")
        return DEFAULT_MODEL
    return models[choice].name or DEFAULT_MODEL


def handle_function_calls(
    function_calls: list[types.FunctionCall],
):
    """
    Handle function calls requested by the model.
    Executes the function calls and appends the responses to the messages.
    Raises an exception if no function responses are received.
    """
    function_responses: list[types.Part] = []
    for fc in function_calls:
        function_call_result = call_function(
            fc,
            verbose=logging.getLogger().isEnabledFor(LOG_VVER),
        )
        if (
            not function_call_result.parts
            or not function_call_result.parts[0].function_response
        ):
            raise Exception(f"Function {fc.name} returned no response.")
        logging.log(
            LOG_VVER, f"-> {function_call_result.parts[0].function_response.response}"
        )
        function_responses.append(function_call_result.parts[0])

    if not function_responses:
        raise Exception("No function responses received, exiting.")

    return function_responses


class ModelResponse(NamedTuple):
    """A named tuple to hold the model response and token counts."""

    text: str | None
    prompt_tokens: int
    response_tokens: int


def call_model(
    model: str,
    client: Client,
    messages: list[types.Content],
) -> ModelResponse:
    """
    Call the Gemini AI model with the provided messages and return the response.
    If the model returns function calls, execute them.
    Returns a tuple of the final response text, prompt token count, and response token count.
    If no final response is generated, returns None for the text.
    """
    res = client.models.generate_content(  # pyright: ignore[reportUnknownMemberType]
        model=model,
        contents=messages,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT, tools=[available_functions]
        ),
    )

    if (
        not res.usage_metadata
        or not res.usage_metadata.prompt_token_count
        or not res.usage_metadata.candidates_token_count
    ):
        logging.warning("No usage metadata found in the response, using 0 tokens.")
        prompt_tokens = res_tokens = 0
    else:
        prompt_tokens = res.usage_metadata.prompt_token_count
        res_tokens = res.usage_metadata.candidates_token_count

    if res.candidates:
        for candidate in res.candidates:
            messages.append(candidate.content) if candidate.content else None

    if not res.function_calls:
        return ModelResponse(
            text=res.text,
            prompt_tokens=prompt_tokens,
            response_tokens=res_tokens,
        )

    function_responses = handle_function_calls(res.function_calls)

    messages.append(
        types.Content(
            role="tool",
            parts=function_responses,
        )
    )
    return ModelResponse(
        text=None,
        prompt_tokens=prompt_tokens,
        response_tokens=res_tokens,
    )


def main():
    client = get_client()

    args = parse_args()
    verbosity = (
        LOG_VVER
        if cast(bool, args.very_verbose)
        else LOG_VER
        if cast(bool, args.verbose)
        else 0
    )
    setup_logging(verbosity)
    selectModel = cast(bool, args.model_select)
    user_prompt = cast(str, args.prompt)

    model: str = DEFAULT_MODEL if not selectModel else select_model(client)
    logging.log(LOG_VER, f"Using model: {model}")

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]
    tokens = TokenCounter()
    iterations = 0

    for iterations in range(MAX_ITERATIONS):
        try:
            final_response, prompt_tokens, res_tokens = call_model(
                model, client, messages
            )
            tokens.add(prompt_tokens, res_tokens)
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

    logging.log(LOG_VER, f"User prompt: {user_prompt}")
    logging.log(LOG_VER, f"Prompt tokens: {tokens.prompt}")
    logging.log(LOG_VER, f"Response tokens: {tokens.response}")


if __name__ == "__main__":
    main()
