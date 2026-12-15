import query
import embeddingAi
import os
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import frontend
import urllib.request
import gradio as gr

#vectordb = Chroma.from_documents(
 #   documents=query.results,
#    embedding=embeddingAi.embedding)
#retriever = vectordb.as_retriever(search_kwargs={"k": 2})

#docs = retriever.get_relevant_documents("비트코인이 궁금해")
#print('유사 문서 개수 :', len(docs))
#print('--' * 20)
#print('첫번째 유사 문서 :', docs[0])
#print('두번째 유사 문서 :', docs[1])

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

# 입력/출력값에 대한 타입 정의
class AppSTate(BaseModel):
    qustion : str = Field(default="") # 사용자 입력값, 기본 : ""
    answer : str = Field(default="")     # 대답, 기본값 : ""

# 모델 선택
llm = ChatOpenAI(model="gpt-6-luna")

# llm의 상태를 정의하고 질문, 대답을 수행하는 함수 ask_llm

# state : 변동성있는 값(변수, 이벤트 핸들러)을 정의하기 위한 클래스 
# AppSTate : pydantic 모델을 만들기 위한 기본 클래스로, data : Any
def ask_llm(state: AppSTate) -> AppSTate:
    msg = [
        ("system", "너는 질문에 간결하게 답하는 상담사 직원이다."),
        ("human", state.qustion),
    ]
    # invoke : 작업 실행, 파일 조작 자동화 라이브러리
    # msg를 llm에 넣어 실행해 out에 저장
    out = llm.invoke(msg)
    # 사용자의 입력은 변동성이 있기에 state.를 붙여서 user_input에 저장
    # 실행 결과를 프로그램이 읽게 좋게 변수 answer에 저장
    return AppSTate(qustion=state.qustion, answer=out.content)

# langGraph 부분
# langgrapg를 코딩하기 위한 빌더
graph = StateGraph(AppSTate)
# node명 ask_llm에 las_llm 함수 정의
graph.add_node("ask_llm", ask_llm)
# 시작 노드 정의
graph.add_edge(START, "ask_llm")
# 종료 노드 정의
graph.add_edge("ask_llm", END)
# 빌더된 것을 실해아 가능 객체로 변환
app = graph.compile()

if __name__ == "__main__":
    result = app.invoke(AppSTate(qustion="파이썬이 뭐야?"))
    print(result)