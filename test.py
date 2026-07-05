"""
test.py

Purpose: Sanity check to confirm the Gemini API setup is working.
This is NOT the actual agent project — just a one-time test to verify:
  1. The API key in .env is valid
  2. The google-genai SDK is installed correctly
  3. We can successfully send a prompt and receive a response from Gemini

If this prints a real answer, the connection is confirmed working,
and we can move on to building the actual agent demo.
"""

import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

# Send a single prompt to the model and wait for its response
response = client.models.generate_content(
    model="gemini-2.5-flash",  # which model to use — Flash is the free-tier-friendly one
    contents="Explain what an AI agent is in two sentences."  # the actual prompt/question
)

# response.text holds the model's answer as plain text — print it so we can see it worked
print(response.text)