# 🚦 CCTV 교통 법규 위반 감지 시스템

> CCTV 영상을 활용한 교통 법규 위반 자동 감지 시스템

**📖 배포 가이드: [`배포가이드.md`](배포가이드.md) 참고**

## 📁 프로젝트 구조

```
S13P31A302/
├── back/                       # FastAPI 백엔드
│   ├── app/                    # 애플리케이션 코드
│   │   ├── __init__.py
│   │   ├── main.py            # 메인 애플리케이션
│   │   ├── models.py          # DB 모델
│   │   ├── database.py        # DB 설정
│   │   ├── routers/           # API 라우터
│   │   │   ├── auth.py        # 인증 API
│   │   │   └── event.py       # 이벤트 API
│   │   ├── schemas/           # Pydantic 스키마
│   │   │   ├── auth.py
│   │   │   └── event.py
│   │   └── utils/             # 유틸리티
│   │       └── ip_utils.py
│   ├── Dockerfile             # Docker 이미지 정의
│   ├── requirements.txt       # Python 의존성
│   └── README.md
│
├── front/                      # 프론트엔드 (예정)
│   └── README.md
│
├── ai/                         # AI 모델 (예정)
│   └── README.md
│
├── nginx/                      # Nginx 설정
│   └── conf.d/
│       ├── default.conf       # 메인 설정 (Blue-Green upstream)
│       └── service-env.inc    # Blue/Green 스위치
│
├── scripts/                    # 유틸리티 스크립트 (예정)
│
├── docker-compose.yml          # Blue-Green 컨테이너 정의
├── deploy.sh                   # 자동 배포 스크립트
├── rollback.sh                 # 롤백 스크립트
├── DEPLOYMENT_GUIDE.md         # 상세 배포 가이드
├── README.md                   # 프로젝트 개요
└── .gitignore                  # Git 제외 파일
```

## 🚀 빠른 시작

### 로컬 개발 (Windows)

```bash
# 1. 가상환경 생성 및 활성화
cd back
python -m venv venv
source venv/Scripts/activate  # Git Bash
# 또는
venv\Scripts\activate  # CMD/PowerShell

# 2. 의존성 설치
pip install -r requirements.txt

# 3. 서버 실행
uvicorn app.main:app --reload

# 4. API 문서 접근
http://localhost:8000/docs
```

### EC2 서버 배포

```bash
# 1. EC2 SSH 접속
ssh root@your-ec2-ip

# 2. 프로젝트 클론
cd /root
git clone https://lab.ssafy.com/your-repo.git
cd S13P31A302

# 3. 초기 설정 (최초 1회)
mkdir -p data logs/blue logs/green
docker network create app-network
docker network connect app-network nginxserver

# 4. 첫 배포 (Blue 컨테이너 먼저 시작!)
docker-compose build backend-blue
docker-compose up -d backend-blue

# 5. Nginx 설정 업데이트
docker cp nginx/conf.d/default.conf nginxserver:/etc/nginx/conf.d/default.conf
docker cp nginx/conf.d/service-env.inc nginxserver:/etc/nginx/conf.d/service-env.inc
docker exec nginxserver nginx -t
docker exec nginxserver nginx -s reload

# 6. 향후 배포는 스크립트로
chmod +x deploy.sh
./deploy.sh
```

## 🏗️ Blue-Green 배포 아키텍처

```
     사용자
       ↓
    Nginx (포트 80)
    ↓      ↓
  Blue   Green
  :8080  :8081
```

- **무중단 배포**: 새 버전을 비활성 컨테이너에 배포 후 전환
- **즉시 롤백**: 문제 발생 시 이전 버전으로 즉시 복귀
- **안전한 배포**: 헬스체크 통과 후에만 트래픽 전환

## 📚 문서

- **[배포 가이드](배포가이드.md)** - 처음부터 끝까지 상세한 배포 가이드
- [API 문서](http://your-server/docs) - FastAPI 자동 생성 문서

## 🛠️ 주요 기능

### 백엔드 (FastAPI)
- ✅ RESTful API
- ✅ 인증/인가 (JWT)
- ✅ 이벤트 관리
- ✅ Blue-Green 배포 지원
- 🚧 AI 모델 통합 (예정)
- 🚧 실시간 알림 (예정)

### 인프라
- ✅ Docker 컨테이너화
- ✅ Blue-Green 무중단 배포
- ✅ Nginx 리버스 프록시
- ✅ 자동 배포 스크립트
- 🚧 CI/CD 파이프라인 (예정)

## 🔧 기술 스택

### Backend
- Python 3.11
- FastAPI 0.119.0
- SQLAlchemy 2.0
- Uvicorn

### Infrastructure
- Docker & Docker Compose
- Nginx
- AWS EC2

### DevOps
- Blue-Green Deployment
- Shell Script Automation

## 📊 API 엔드포인트

```bash
# 헬스체크
GET /health

# 인증
POST /auth/login
POST /auth/register

# 이벤트 (교통 위반 기록)
GET  /events
POST /events
GET  /events/{id}
```

## 🔄 배포 프로세스

```bash
# 1. 코드 업데이트
git pull origin main

# 2. 자동 배포
./deploy.sh
# → 현재 활성 서비스 확인
# → 비활성 컨테이너에 새 버전 배포
# → 헬스체크
# → Nginx upstream 전환
# → 무중단 배포 완료

# 3. 롤백 (필요시)
./rollback.sh
```

## 🐛 트러블슈팅

```bash
# 로그 확인
docker logs -f backend-blue
docker logs -f backend-green

# 헬스체크
curl http://localhost:8080/health  # Blue
curl http://localhost:8081/health  # Green
curl http://localhost/health        # 현재 활성

# 컨테이너 상태
docker-compose ps

# 네트워크 확인
docker network inspect app-network
```

## 👥 팀

- **인프라**: Blue-Green 배포 시스템 구축
- **백엔드**: FastAPI 개발
- **프론트엔드**: (예정)
- **AI**: (예정)

## 📝 라이선스

이 프로젝트는 SSAFY 프로젝트입니다.

## 🔗 링크

- [배포 서버](http://your-ec2-ip)
- [API 문서](http://your-ec2-ip/docs)
- [GitHub Repository](https://github.com/your-repo)

---

**Status**: 🟢 Active Development
