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

# PostgreSQL 연결 정보
DB_HOST = "localhost"   # @param {type : "string"}
DB_PORT = "5432"        # @param {type : "string"}
DB_NAME = "project"     # @param {type : "string"}
DB_USER = "project"     # @param {type : "string"}
DB_PASSWORD = "project" # @param {type : "string"}


# postgreSQL 연결 위한 함수
def get_db_connection():
    return psycopg.connect(
        host = DB_HOST, 
        port = DB_PORT,
        database = DB_NAME,
        user = DB_USER,
        password = DB_PASSWORD
    )

class TextData(BaseModel):
    content: str
    use_openai: bool = True
    query : str

@app.get("/")

@app.post("/add_text/")
def add_text(data: TextData):

    model_id = "text-embedding-ada-002"
    conn = get_db_connection()
    cur = conn.cursor()
    # .txt 파일명을 가져와서 ist로 저장
    files = list(glob(os.path.join(r'./data', '*.txt')))
    # print(files)
    # 가져온 파일명을 하나씩 실행해 읽어오기
    for idx, i in enumerate(files,id=1):
        with open(i, 'r', encoding='utf-8') as f: 
            content = f.read() 
            cur.execute("INSERT INTO documents VALUES (%s, %s, %s)", (idx, i, content))
            # print(content)

    cur.execute("SELECT id, content FROM documents")
    documents = cur.fetchall()

    for doc_id, doc_content, in documents:
        embedding = openai.embeddings.create(input=doc_content, model=model_id)['data'][0]['embedding']
        cur.execute("INSERT INTO document_embeddings (id, embedding) VALUES (%s, %s) : ", (doc_id, embedding))
        conn.commit()

    conn.commit()

    cur.execute(query.query)
    results = cur.fetchall()
    return {"query" : content}

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", reload=True)