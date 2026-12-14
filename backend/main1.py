from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import psycopg2
import openai
from typing import List
import uvicorn
from dotenv import load_dotenv
import os
from glob import glob

#openai api키 가져오기
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

#api 제작을위한 프레임워크 가져오기
app = FastAPI()

# PostgreSQL 연결 정보
DB_HOST = "localhost"   # @param {type : "string"}
DB_PORT = "5432"        # @param {type : "string"}
DB_NAME = "study_dB"     # @param {type : "string"}
DB_USER = "study_user"     # @param {type : "string"}
DB_PASSWORD = "project" # @param {type : "string"}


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

    model_id = "text-embedding-ada-002"

    # .txt 파일명을 가져와서 ist로 저장
    files = list(glob(os.path.join(r'./data', '*.txt')))
    # print(files)
    # 가져온 파일명을 하나씩 실행해 읽어오기
    for i in files:
        with open(i, 'r', encoding='utf-8') as f: 
            content = f.read() 
            # print(content)
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, content FROM documents")
    # response = openai.Embedding.create(input=data.content, model="text-embedding-ada-002")
    # embedding = response['data'][0]['embedding']
    try:
        # 벡터를 PostgreSQL에 삽입
        cur.execute("SELECT id, content FROM documents")
        documents = cur.fetchall()

        for doc_id, doc_content in documents:
            embedding = openai.Embedding.create(input=doc_content, model=model_id)['data'][0]['embedding']
            cur.execute("INSERT INTO document_embeddings (id, embedding) VALUES (%s, %s);", (doc_id, embedding))
            conn.commit()
        query = """
WITH pgv AS (
    SELECT embedding
      FROM document_embeddings JOIN documents USING (id)
     WHERE title = 'pgvector'
)
SELECT title, content
  FROM document_embeddings
  JOIN documents USING (id)
 WHERE embedding <-> (SELECT embedding FROM pgv) < 0.5;"""
        cur.execute(query)

# Fetch results
        results = cur.fetchall()

# Print results in a nice format
        for doc_title, doc_content in results:
            print(f"Document title: {doc_title}")
            print(f"Document text: {doc_content}")
            print()

    

# Commit and close the database connection
# conn.commit()
#         return {"message": "Vector added successfully", "id": cur.fetchone()[0]}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", reload=True)