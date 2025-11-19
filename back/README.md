# RoadCop Backend

이 프로젝트는 RoadCop 애플리케이션의 백엔드 서버로, FastAPI를 사용하여 개발되었습니다. 교통 위반 관리, 사용자 인증, 대시보드 기능을 위한 RESTful API를 제공합니다.

## 의존성
```
Windows 11
Python 3.9
FastAPI
uvicorn
PostgreSQL 15
Redis
AWS S3
MQTT
```

## 프로젝트 구조

```
├── app/                    # 메인 애플리케이션 디렉토리
│   ├── main.py             # 애플리케이션 진입점
│   ├── database.py         # 데이터베이스 연결 관리
│   ├── models.py           # SQLAlchemy ORM 모델
│   ├── socket_server.py    # WebSocket 서버 구현
│   ├── routers/            # API 라우트 정의
│   │   ├── auth.py         # 인증 엔드포인트
│   │   ├── dashboards.py   # 대시보드 엔드포인트
│   │   ├── notices.py      # 고지서 엔드포인트
│   │   ├── violations.py   # 위반 이벤트 관리 엔드포인트
│   │   └── violations_mqtt.py # MQTT 관련 위반 엔드포인트
│   ├── schemas/            # 요청/응답 검증을 위한 Pydantic 모델
│   │   ├── auth.py         # 인증 관련 스키마
│   │   ├── base_schema.py  # camel case와 snake case를 자동 변환하는 기본 스키마 클래스
│   │   ├── dashboard.py    # 대시보드 관련 스키마
│   │   ├── notice.py       # 고지서 관련 스키마
│   │   └── violation.py    # 위반 이벤트 관련 스키마
│   ├── services/           # 비즈니스 로직 및 외부 서비스 통합
│   │   ├── s3_service.py   # AWS S3 통합
│   │   └── video_transcoder.py # 비디오 트랜스코딩 서비스
│   ├── schedulers/         # 예약된 작업
│   │   └── cleaner.py      # S3 데이터 정리 작업
│   ├── utils/              # 유틸리티 함수 및 헬퍼
│   │   ├── auth_utils.py   # 인증 유틸리티
│   │   ├── ip_utils.py     # IP 주소 유틸리티
│   │   ├── mqtt_manager.py # MQTT 연결 관리
│   │   ├── redis_utils.py  # Redis 연결 및 유틸리티
│   │   ├── timebox.py      # 시간 관련 유틸리티
│   │   ├── violation_utils.py # 위반 처리 유틸리티
│   │   └── ws_manager.py   # WebSocket 연결 관리
│   └── tests/              # 테스트 스위트
├── migrations/             # Alembic 데이터베이스 마이그레이션
├── cctv_mapping/           # CCTV 매핑 데이터
├── .env                    # 환경 변수
├── alembic.ini             # Alembic 설정
├── requirements.txt        # 프로덕션 의존성
├── requirements-dev.txt    # 개발 의존성
├── seed_dummy.py           # 테스트 데이터 시딩을 위한 Python 스크립트
└── seed_dummy.sql          # 테스트 데이터 시딩을 위한 SQL 스크립트
```

## 주요 기능

- **사용자 인증**: 안전한 로그인 및 사용자 관리
- **교통 위반 관리**: 교통 위반 기록, 처리 및 관리
- **대시보드**: 교통 데이터의 분석 및 시각화
- **알림 시스템**: 시스템 이벤트에 대한 알림 및 공지
- **WebSocket 지원**: 실시간 통신
- **MQTT 통합**: IoT 장치 통신용
- **S3 통합**: 비디오 및 이미지를 위한 파일 저장소
- **비디오 트랜스코딩**: 비디오 콘텐츠 처리

## 기술 스택

- **FastAPI**: API 구축을 위한 고성능 웹 프레임워크
- **SQLAlchemy**: SQL 도구 및 객체 관계 매핑
- **Alembic**: 데이터베이스 마이그레이션 도구
- **Pydantic**: 데이터 검증 및 설정 관리
- **Redis**: 캐싱에 사용되는 인메모리 데이터 구조 저장소
- **MQTT**: IoT 통신을 위한 경량 메시징 프로토콜
- **AWS S3**: 미디어 파일용 클라우드 저장소
- **WebSockets**: 실시간 양방향 통신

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

## 개발 환경

1. 개발 의존성 설치:
   ```
   pip install -r requirements-dev.txt
   ```
2. 테스트 실행:
   ```
   pytest
   ```

## API 문서

서버가 실행되면 다음 주소에서 API 문서에 접근할 수 있습니다:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc