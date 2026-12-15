from ollama import chat
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv(override=True)

context = "how are you doing? can you tell me my name?" ## question we are asking

## Ollama
response = chat(
    model="LiquidAI/lfm2.5-2.6b",
    messages=[{"role": "user", "content": context}],
)

print(response.message.content)

print("\n----------------------------------------------------\n")
## OpenAI library
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
openrouter = OpenAI(base_url=OPENROUTER_BASE_URL, api_key=openrouter_api_key)

print(response.choices[0].message.content)                                                                                                                                                                                                                                                                                    