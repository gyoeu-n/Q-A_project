from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
import uvicorn
import query

app = FastAPI()


@app.get("/")
def home():
    return{"Hello" : "GET"}
 
@app.post("/Q&A")
def Qusteion(Qusteion : str):
    return {"Hello" : "POST", "Qusteion" : Qusteion}

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", reload=True)