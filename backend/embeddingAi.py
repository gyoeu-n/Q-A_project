import openai
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

def get_openai_embedding(text: str):
    response = openai.Embedding.create(
        input = text,
        model = "text-embedding-ada-002"
    )
    return response['data'][0]['embedding']

vector = get_openai_embedding("PostgreSQL is an advanced database.")
print(len(vector))