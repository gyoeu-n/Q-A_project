# from fastapi import FastAPI, Form
# from pydantic import BaseModel
# import psycopg
# import openai
# from typing import Annotated
# import uvicorn
# from dotenv import load_dotenv
# import os
# from glob import glob
# import query

# #openai api키 가져오기
# load_dotenv()
# api_key = os.getenv("OPENAI_API_KEY")

# #api 제작을위한 프레임워크 가져오기
# app = FastAPI()

# # PostgreSQL 연결 정보
# DB_HOST = "localhost"   # @param {type : "string"}
# DB_PORT = "5432"        # @param {type : "string"}
# DB_NAME = "project"     # @param {type : "string"}
# DB_USER = "project"     # @param {type : "string"}
# DB_PASSWORD = "project" # @param {type : "string"}


# # postgreSQL 연결 위한 함수
# def get_db_connection():
#     return psycopg.connect(
#         host = DB_HOST, 
#         port = DB_PORT,
#         database = DB_NAME,
#         user = DB_USER,
#         password = DB_PASSWORD
#     )

# class TextData(BaseModel):
#     content: str
#     use_openai: bool = True
#     query : str

# @app.get("/")

# @app.post("/add_text/")
# def add_text(content : Annotated[str, Form()], query : Annotated[str, Form()]):
    
#     conn=get_db_connection()
#     conn.commit()
#     cur = conn.cursor()
#     cur.execute(query.query)
#     results = cur.fetchall()
#     return {"results" : results}

# if __name__ == "__main__":
#     uvicorn.run("main:app", host="127.0.0.1", reload=True)