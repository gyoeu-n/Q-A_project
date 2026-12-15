import psycopg
import databasecreate
from fastapi import FastAPI, Request
import uvicorn
from pydantic import BaseModel, Field


app = FastAPI()

class AppSTate(BaseModel):
    question : str = Field(default="") # 사용자 입력값, 기본 : ""
    result : str = Field(default="")     # 대답, 기본값 : ""

@app.get("/")
def home():
    return{"Hello" : "GET"}



@app.post("/")
def query(question: AppSTate):
    query = """
    WITH pgv AS (
        SELECT embedding
        FROM faq
        WHERE content LIKE %s
        LIMIT 1
    )
    SELECT title, content
    FROM faq
    WHERE embedding <-> (SELECT embedding FROM pgv) < 0.3;
    """
    question = (f"%{question.question}%",)
    databasecreate.cur.execute(query, question)
    result = databasecreate.cur.fetchall()

    return {"result" : result}

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", reload=True)