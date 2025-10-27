# main.py
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
import models
from database import engine
import uvicorn

# 라우터 import 추가
from routers import auth

# DB 파일에 테이블 존재하지 않을 시 바로 생성
models.Base.metadata.create_all(bind=engine)
app = FastAPI()

origins = [
    "http://localhost:5173",
]

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 라우터 등록 추가
app.include_router(auth.router)

@app.get("/hello")
def hello():
    return {"message": "안녕하세요"}

# 터미널에 "python main.py" 입력하면 서버 실행
if __name__ == "__main__" :
    uvicorn.run(app)