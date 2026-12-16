from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import psycopg
import openai
from typing import List
import uvicorn
from dotenv import load_dotenv
import os
from glob import glob
import query

#openai api키 가져오기
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

#api 제작을위한 프레임워크 가져오기
app = FastAPI()

# postgreSQL 연결 위한 함수
def get_db_connection():
    return psycopg.connect(
        host = os.getenv("DB_HOST"), 
        port = os.getenv("DB_PORT"),
        dbname = os.getenv("DB_NAME"),
        user = os.getenv("DB_USER"),
        password = os.getenv("DB_PASSWORD")
    )

class TextData(BaseModel):
    question : str

@app.get("/")

@app.post("/")
def qu(question: TextData):
    conn = get_db_connection()
    cur = conn.cursor()

    query = """
    WITH pgv AS (
        SELECT embedding
        FROM chunk_table
        WHERE title LIKE %s
        LIMIT 1
    )
    SELECT title, chunk_content
    FROM chunk_table
    WHERE embedding <-> (SELECT embedding FROM pgv) < 0.3;
    """
    question = (f"%{question.question}%",)
    cur.execute(query, question)
    result = cur.fetchall()
    contents = []
    for i in result:
        contents.append(i[1])
    return contents

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", reload=True)