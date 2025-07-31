# pyright: reportUnknownMemberType=false, reportOptionalMemberAccess=false
import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai.types import GenerateContentResponse

_ = load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)


def check_requirements():
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is not set.")
    if len(sys.argv) < 2:
        print("Please provide a prompt as a command line argument.")
        sys.exit(1)


def main():
    check_requirements()
    prompt = sys.argv[1]
    res: GenerateContentResponse = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=prompt,
    )
    print(res.text)
    print(f"Prompt tokens: {res.usage_metadata.prompt_token_count}")
    print(f"Response tokens: {res.usage_metadata.candidates_token_count}")


if __name__ == "__main__":
    main()
