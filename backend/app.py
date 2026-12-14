from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
import chain

app = FastAPI()
templates = Jinja2Templates(directory="backend")

@app.get("/Q&A")
async def Qusteion(qustion : Request):
    return templates.TemplateResponse({qustion})