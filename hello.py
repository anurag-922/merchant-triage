import os
import time
import json



from dotenv import load_dotenv
from google import genai

load_dotenv() # read .env file from current directory

model = os.environ["MODEL"]
client = genai.Client()

prompt = (
    "A merchant writes: 'My settlement for yesterday hasn't arrived, "
    "MID 482910, amount Rs 45,000. Please fix urgently.' "
    "provide json format nothing else"
)

start = time.perf_counter()
response = client.models.generate_content(model=model, contents=prompt)

elapsed = time.perf_counter()-start

try:
    data = json.loads(response.text)
    print("PARSED OK:", data)
except json.JSONDecodeError as e:
    print("PARSE FAILED:", e)
    print("RAW repr:", repr(response.text))

print("Answer:",response.text )
print(f"latency: {elapsed:.2f} seconds")

usage = response.usage_metadata
print("INPUT TOKENS:", usage.prompt_token_count)
print("OUTPUT TOKENS:", usage.candidates_token_count)   
print("THINKING TOKENS:", usage.thoughts_token_count)