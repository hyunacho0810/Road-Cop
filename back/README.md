# Road-Cop Backend

## 의존성
```
Windows 11
Python 3.9
FastAPI
uvicorn
```

## 프로젝트 구조
```
back/
├── app/
│   ├── __init__.py
│   └── main.py
├── models.py
├── requirements.txt
└── seed_dummy.py
```

## 실행 방법
1. 가상 환경 생성 및 활성화
```
python -m venv venv
.\venv\Scripts\activate
```
2. 라이브러리 설치
```
pip install -r requirements.txt
```
3. 서버 실행
```
uvicorn app.main:app --reload
```

## DB 세팅 방법
- 로컬 PostgreSQL 데이터베이스를 먼저 만들어야 합니다.
- 생성 방법: https://ashley-choi.tistory.com/67
  - DBeaver 설치는 선택사항. 굳이 안 하셔도 됩니다


- FastAPI와 PostgreSQL 연결 방법
0. `back` 폴더 내에 `.env` 파일 생성하기
```dotenv
POSTGRESQL_DATABASE_URL=postgresql+psycopg2://{설정한_유저네임_기본값_postgres}:{설정한_비밀번호}@localhost:5432/{설정한_DB_이름}
```
1. 만약 `alembic.ini` 파일과 `migrations` 폴더가 없다면:
```angular2html
alembic init migrations
```
2. 만약 `migrations` 폴더 내에 버전 파일이 없다면:
```angular2html
alembic revision --autogenerate
```
3. 테이블 생성하기
```angular2html
alembic upgrade head
```
4. 더미데이터 삽입하기
```pip
python seed_dummy.py
```
