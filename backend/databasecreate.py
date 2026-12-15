# 파일 벡터에 적재하기 위한 파일
import os
os.environ["PGCLIENTENCODING"] = "UTF8"
from pydantic import BaseModel, ConfigDict  # 데이터 컴증 및 직렬화 수행을 위한 라이브러리
from sqlalchemy import Column, Integer, String, Text
from pgvector.sqlalchemy import Vector
from sqlalchemy.orm import declarative_base
import psycopg
from dotenv import load_dotenv
from glob import glob
import re
from openai import OpenAI

Base = declarative_base()
load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key)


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


if __name__ == "__main__":
        
    # 데이터를 DB에 저장할 때 사용되는 클래스
    class textVectorCreate(BaseModel):
        title: str
        content: str

    # DB에 저장된 내용을 사용자의 요청에 의해 꺼내올 때 사용되는 클래스
    class textVectorResponse(BaseModel):
        id: int
        title: str
        content: str

        model_config = ConfigDict(from_attributes=True)

    # 속성을 DB 테이블의 열로 정의
    class FAQ(Base):
        __tablename__ = "faq"

        id = Column(Integer, primary_key=True, index=True, autoincrement=True)
        title = Column(String, nullable=False)
        content = Column(Text, nullable=False)
        embedding = Column(Vector(1536), nullable=False)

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


    # 현패 폴더 안의 data 폴더 안의 모든 txt파일명 읽어와 list형식으로 저장
    files = list(glob(os.path.join(r'./data', '*.txt')))

    # txt 파일안의 모든 내용을 읽어와 faq 테이블에 적재
    for idx, i in enumerate(files, start = 1):
        try:
            with open(i, "r", encoding="utf-8") as f:
                text = f.read()

        # 만약 utf-8로 읽어오는데 Unicode디코딩 에러가 체949fh tlfgodgkrh, rmeofh dpfjrk EMaus ``값을 반환 후 다음거 실행
        except UnicodeDecodeError:
            with open(i, "r", encoding="cp949", errors="replace") as f:
                text = f.read()
        faq = parse(text)
        print(faq)
        for title, content in faq:
            combined_text = f"{title}{content}"
            response = client.embeddings.create(input=combined_text, model=model_id)
            embedding = response.data[0].embedding
            cur.execute("INSERT INTO faq(title, content, embedding) VALUES( %s, %s, %s)", (title, content, embedding))

        
    conn.commit()