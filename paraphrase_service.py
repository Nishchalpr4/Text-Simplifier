import os
from groq import Groq
from fastapi import HTTPException
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Groq client
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
client = Groq(api_key=GROQ_API_KEY)


async def paraphrase_text(text: str) -> str:
    """
    Paraphrase and simplify text using Groq API with Llama 3.3 70B model.
    Returns the simplified text.
    """
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful assistant that simplifies and paraphrases text. Make the text clear, simple, and easy to understand. Return only the paraphrased text, nothing else."
                },
                {
                    "role": "user",
                    "content": text
                }
            ],
            max_tokens=1024,
            temperature=0.7
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        error_type = type(e).__name__

        if "AuthenticationError" in error_type:
            raise HTTPException(
                status_code=500,
                detail="Invalid Groq API key. Please check your .env file."
            )
        elif "RateLimitError" in error_type:
            raise HTTPException(
                status_code=429,
                detail="Rate limit exceeded. Please try again shortly."
            )
        else:
            raise HTTPException(
                status_code=500,
                detail=f"Paraphrasing failed: {str(e)}"
            )
