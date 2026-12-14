from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import psycopg2
import openai
from typing import List
import uvicorn
from dotenv import load_dotenv
import os

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

app = FastAPI()

# PostgreSQL 연결 정보
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "project"
DB_USER = "project"
DB_PASSWORD = "project"

# postgreSQL 연결 위한 함수
def get_db_connection():
    return psycopg2.connect(
        host = DB_HOST, 
        port = DB_PORT,
        database = DB_NAME,
        user = DB_USER,
        password = DB_PASSWORD
    )

class TextData(BaseModel):
    content: str
    use_openai: bool = True

@app.post("/add_text/")
def add_text(data: TextData):
    conn = get_db_connection()
    cur = conn.cursor()
    response = openai.Embedding.create(input=data.content, model="text-embedding-ada-002")
    embedding = response['data'][0]['embedding']
    try:
        # 벡터를 PostgreSQL에 삽입
        cur.execute(
            "INSERT INTO embeddings (content, embedding) VALUES (%s, %s) RETURNING id;",
            (data.content, embedding)
        )
        conn.commit()
        return {"message": "Vector added successfully", "id": cur.fetchone()[0]}
    
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", reload=True)