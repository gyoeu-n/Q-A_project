# 파일 벡터에 적재하기 위한 파일
import os
os.environ["PGCLIENTENCODING"] = "UTF8"
from pydantic import BaseModel, ConfigDict  # 데이터 컴증 및 직렬화 수행을 위한 라이브러리
from sqlalchemy.orm import declarative_base
import psycopg
from dotenv import load_dotenv
from glob import glob
import re
from openai import OpenAI
from langchain_experimental.text_splitter import SemanticChunker
from langchain_openai.embeddings import OpenAIEmbeddings

Base = declarative_base()
load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key)

# OpenAI 임베딩을 사용하여 의미론적 청크 분할기를 초기화합니다.
text_splitter = SemanticChunker(OpenAIEmbeddings())

model_id = "text-embedding-ada-002"

def get_db_connection():
    return psycopg.connect(
        host = os.getenv("DB_HOST"), 
        port = os.getenv("DB_PORT"),
        dbname = os.getenv("DB_NAME"),
        user = os.getenv("DB_USER"),
        password = os.getenv("DB_PASSWORD"),
)
conn=get_db_connection()
cur=conn.cursor()

    # titile과 content 나누기 위한 함수
def parse(text: str):
    faq = []
        # 1. '\n\n\n' 기준으로 덩어리 나누기 
    blocks = text.split("\n\n\n")
    for block in blocks:
        if "?" not in block:
            continue

            # '?'를 기준으로 앞부분(질문)과 뒷부분(답변) 나누기
        q_part, a_part = block.split("?", 1)
        title = (q_part + "?").strip()
        content = a_part.strip()

        if title and content:
            faq.append((title, content))

    return faq

if __name__ == "__main__":
    # 현패 폴더 안의 data 폴더 안의 모든 txt파일명 읽어와 list형식으로 저장
    files = list(glob(os.path.join(r'./data', '*.txt')))

        # txt 파일안의 모든 내용을 읽어와 테이블에 적재
    for idx, i in enumerate(files, start = 1):
        try:
            with open(i, "r", encoding="utf-8") as f:
                text = f.read()

            # 만약 utf-8로 읽어오는데 Unicode디코딩 에러가 체949fh tlfgodgkrh, rmeofh dpfjrk EMaus ``값을 반환 후 다음거 실행
        except UnicodeDecodeError:
            with open(i, "r", encoding="cp949", errors="replace") as f:
                text = f.read()
        faq = parse(text)
        # print(faq)
        for title, content in faq:
            combined_text = f"{title}{content}"
            chunks = text_splitter.split_text(content)
            response = client.embeddings.create(input=combined_text, model=model_id)
            embedding = response.data[0].embedding
            for cIdx, chunk_content in enumerate(chunks, start = 0):
                print(chunks[cIdx])
                cur.execute("INSERT INTO chunk_table(title_id, title, chunk_id, chunk_content, embedding) VALUES( %s, %s, %s, %s, %s)", (idx, title, cIdx, chunk_content, embedding))

            
    conn.commit()