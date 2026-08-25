import os
import time
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("ERROR: GEMINI_API_KEY is not set")
    exit()

print("API key found.")

client = genai.Client(api_key=api_key)

for attempt in range(1, 4):
    print(f"Attempt {attempt}/3...")

    try:
        response = client.models.generate_content(
            model="gemini-3.7-flash",
            contents="Reply with exactly: Gemini is working"
        )

        print("\nSUCCESS!")
        print(response.text)
        break

    except Exception as e:
        print(f"Error: {type(e).__name__}")
        print(e)

        if attempt < 3:
            wait_time = 2 ** attempt
            print(f"Retrying in {wait_time} seconds...\n")
            time.sleep(wait_time)
        else:
            print("\nGemini is currently unavailable.")
            print("The API key was detected, but the server did not accept the request.")