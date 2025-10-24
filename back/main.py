from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
import models
from database import engine
import uvicorn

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

@app.get("/hello")
def hello():
    return {"message": "안녕하세요"}

# 터미널에 "python main.py" 입력하면 서버 실행
if __name__ == "__main__" :
	uvicorn.run(app)
