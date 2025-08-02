from concurrent.futures import ThreadPoolExecutor, as_completed
from dotenv import load_dotenv
import fitz 
import openai
import os
import json

load_dotenv()

client = openai.OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)


def ai_request(system_message: str, user_message: str):
    try:
        response = client.chat.completions.create(
        model="openai/gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_message}
            ]
        )
        print("Done")
        return response.choices[0].message.content

    except Exception as e:
        print(f"Error with model {e}")
        return f"Error with model {e}"
    


class PdfProcess:
    def __init__(self, file_path: str, chunk_size: int = 3):
        self.file_path = file_path
        self.chunk_size = chunk_size
        self.text_page = []
        self.ai_summary = ""

    
    
    