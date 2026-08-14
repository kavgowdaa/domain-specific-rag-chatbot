import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from .env")

client = genai.Client(api_key=API_KEY)


def generate_answer(question, context):
    prompt = f"""
You are a helpful assistant for answering questions about a candidate's resume.

Use ONLY the information provided in the context below.

If the answer is not present in the context, say:
"I couldn't find that information in the provided resume.
If the question asks for the "main skill", "primary skill", or "most important skill",
identify the skill most strongly emphasized in the provided resume context.
Do not simply list all skills."

Context:
{context}

Question:
{question}

Answer clearly and concisely:
"""

    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=prompt
    )

    return response.text