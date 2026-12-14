import os
os.environ["PGCLIENTENCODING"] = "UTF8"
import psycopg
from openai import OpenAI
from dotenv import load_dotenv
from glob import glob
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
data_dir = BASE_DIR.parent / "data"

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
clinet = OpenAI(api_key=api_key)


# Pick the embedding model
model_id = "text-embedding-ada-002"

DB_HOST = "localhost"   # @param {type : "string"}
DB_PORT = "5432"        # @param {type : "string"}
DB_NAME = "study_db"     # @param {type : "string"}
DB_USER = "study_user"     # @param {type : "string"}
DB_PASSWORD = "password" # @param {type : "string"}


# postgreSQL 연결 위한 함수
def get_db_connection():
    return psycopg.connect(
        host = DB_HOST, 
        port = DB_PORT,
        dbname = DB_NAME,
        user = DB_USER,
        password = DB_PASSWORD,
    )
conn = get_db_connection()
cur = conn.cursor()

files = list(glob(os.path.join(r'./data', '*.txt')))
    # print(files)
    # 가져온 파일명을 하나씩 실행해 읽어오기
for idx, i in enumerate(files, start=1):
    try:
        with open(i, "r", encoding="utf-8") as f:
            content = f.read()
    except UnicodeDecodeError:
        with open(i, "r", encoding="cp949", errors="replace") as f:
            content = f.read()

    cur.execute(
        "INSERT INTO documents VALUES (%s, %s, %s)",
        (idx, i, content),
    )

cur.execute("SELECT id, content FROM documents")
documents = cur.fetchall()

for doc_id, doc_content in documents:
    safe_text = (doc_content or "")[:8000]
    if not safe_text.strip():
        continue

    response = clinet.embeddings.create(input=safe_text, model=model_id)
    embedding = response.data[0].embedding
    cur.execute(
        "INSERT INTO document_embeddings (id, embedding) VALUES (%s, %s);",
        (doc_id, embedding),
    )

conn.commit()


