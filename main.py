import os
from dotenv import load_dotenv
from google import genai

_ = load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)
prompt = "Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum."
res = client.models.generate_content(model="gemini-2.0-flash-001", contents=prompt)
print(res.text)
print(f"Prompt tokens: {res.usage_metadata.prompt_token_count}")
print(f"Response tokens: {res.usage_metadata.candidates_token_count}")