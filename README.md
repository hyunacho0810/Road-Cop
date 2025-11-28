# 🚦 Road-Cop

> **엣지 디바이스 기반 비정상주행 자동 탐지 AI CCTV 서비스**

<div align="center">

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/Python-3.9-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.119.0-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-19.1.1-61DAFB?logo=react&logoColor=black)
![Docker](https://img.shields.io/badge/Docker-24.x-2496ED?logo=docker&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-4169E1?logo=postgresql&logoColor=white)

[데모 보기](#데모) · [문서](#문서) · [이슈 제기](../../issues)

</div>

---

## 📋 목차

- [프로젝트 개요](#-프로젝트-개요)
- [주요 기능](#-주요-기능)
- [시스템 아키텍처](#-시스템-아키텍처)
- [기술 스택](#-기술-스택)
- [빠른 시작](#-빠른-시작)
- [설치 및 실행](#-설치-및-실행)
- [프로젝트 구조](#-프로젝트-구조)
- [API 문서](#-api-문서)
- [배포](#-배포)
- [개발 가이드](#-개발-가이드)
- [팀](#-팀)
- [라이선스](#-라이선스)

---

## 🎯 프로젝트 개요

**Road-Cop**은 실시간 교통 위반 탐지 및 관리 시스템으로, AI 기반 영상 분석을 통해 비정상 주행 행위를 자동으로 감지하고 기록합니다.

### 프로젝트 배경

현대 도시의 교통 안전 관리는 인력과 시간의 제약으로 인해 한계가 있습니다. Road-Cop은 AI와 엣지 컴퓨팅 기술을 활용하여 다음 문제를 해결합니다:

- 🚨 **실시간 위반 탐지**: CCTV 영상에서 교통 위반을 실시간으로 감지
- 📊 **데이터 기반 분석**: 위반 통계 및 패턴 분석을 통한 정책 수립 지원
- 🤖 **자동화된 관리**: 인력 투입 없이 24시간 모니터링 가능

### 프로젝트 목적

1. **교통 안전 향상**: 위반 행위에 대한 즉각적인 탐지 및 대응
2. **효율적인 관리**: 경찰서별 관할 구역 통계 및 대시보드 제공
3. **확장 가능한 플랫폼**: 다양한 AI 모델 및 센서 통합 가능
4. **비용 절감**: 자동화된 시스템으로 인건비 및 운영비 절감

---

## ✨ 주요 기능

### 1. 실시간 교통 위반 탐지

- **AI 기반 분석**: YOLOv8, LaneATT 등 최신 딥러닝 모델 활용
- **다양한 위반 유형 지원**:
  - 불법 유턴
  - 중앙선 침범
  - 횡단보도 보행자 방해
  - 신호 위반
- **엣지 디바이스 지원**: NVIDIA Jetson Nano를 통한 현장 추론

### 2. 실시간 대시보드

- **WebSocket 기반 실시간 업데이트**
- **지역별 위반 통계**:
  - 오늘의 위반 건수
  - 시간대별 위반 추이
  - 위반 유형별 분포
- **카카오 맵 연동**: 위반 발생 위치 시각화
- **CCTV 실시간 스트리밍**: HLS 기반 영상 재생

### 3. 위반 내역 관리

- **상세 검색 및 필터링**:
  - 날짜, 위반 유형, 경찰서별 검색
  - 차량 번호판 검색
  - 처리 상태별 필터링
- **증거 자료 관리**:
  - 위반 장면 이미지 (Scene)
  - 차량 번호판 이미지 (Plate)
  - 전체 영상 (Video)
- **S3 자동 업로드**: AWS S3를 통한 안전한 파일 저장

### 4. 경찰서 권한 관리

- **경찰서별 인증**: JWT 기반 토큰 인증
- **관할 구역 관리**: 경찰서별 담당 CCTV 및 위반 내역 분리
- **공지사항 시스템**: 경찰서별 공지사항 등록 및 관리

### 5. QR 코드 영상 공유

- **일회용 QR 생성**: 위반 영상 공유를 위한 임시 링크
- **만료 시간 설정**: 보안을 위한 자동 만료 처리
- **모바일 최적화**: 스마트폰에서 바로 확인 가능

---

## 🏗️ 시스템 아키텍처

### 전체 아키텍처

```
┌─────────────────────────────────────────────────────────────┐
│                         Internet                             │
└────────────────────────┬────────────────────────────────────┘
                         │
            ┌────────────▼────────────┐
            │   Nginx (HTTPS/WSS)     │  ← SSL Termination
            │   Reverse Proxy          │  ← Load Balancer
            └────────────┬────────────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
┌───────▼──────┐  ┌─────▼──────┐  ┌─────▼──────┐
│  Frontend    │  │  Backend   │  │  Backend   │
│   (React)    │  │   Blue     │  │   Green    │
│   Nginx      │  │  FastAPI   │  │  FastAPI   │
└──────────────┘  └─────┬──────┘  └─────┬──────┘
                        │                │
        ┌───────────────┴────────────────┴──────────┐
        │                                            │
┌───────▼───────┐  ┌──────────┐  ┌────────────┐   │
│  PostgreSQL   │  │  Redis   │  │    MQTT    │   │
│   Database    │  │  Cache   │  │   Broker   │   │
└───────────────┘  └──────────┘  └──────┬─────┘   │
                                         │         │
                                  ┌──────▼──────┐  │
                                  │     EMB     │  │
                                  │  (Jetson)   │  │
                                  │ AI Pipeline │  │
                                  └─────────────┘  │
                                         │         │
                                  ┌──────▼──────┐  │
                                  │   AWS S3    │◄─┘
                                  │   Storage   │
                                  └─────────────┘
```

---

## 🛠️ 기술 스택

### Backend

| 기술 | 버전 | 용도 |
|------|------|------|
| **Python** | 3.9 | 백엔드 언어 |
| **FastAPI** | 0.119.0 | REST API 프레임워크 |
| **Uvicorn** | 0.38.0 | ASGI 서버 |
| **SQLAlchemy** | 2.0.44 | ORM |
| **Alembic** | 1.16.5 | DB 마이그레이션 |
| **PostgreSQL** | 15 | 관계형 데이터베이스 |
| **Redis** | 7 | 캐시 및 세션 저장소 |
| **Socket.IO** | 5.14.3 | WebSocket 통신 |
| **APScheduler** | 3.11.1 | 스케줄링 작업 |
| **PyJWT** | 2.10.1 | JWT 인증 |
| **Boto3** | 1.40.59 | AWS S3 연동 |

### Frontend

| 기술 | 버전 | 용도 |
|------|------|------|
| **React** | 19.1.1 | UI 프레임워크 |
| **TypeScript** | 5.9.3 | 타입 안정성 |
| **Vite** | 7.1.7 | 빌드 도구 |
| **TanStack Query** | 5.90.5 | 서버 상태 관리 |
| **Zustand** | 5.0.8 | 클라이언트 상태 관리 |
| **React Router** | 7.9.4 | 라우팅 |
| **Tailwind CSS** | 4.1.16 | 스타일링 |
| **Socket.IO Client** | 4.8.1 | WebSocket 클라이언트 |
| **Axios** | 1.12.2 | HTTP 클라이언트 |
| **React Kakao Maps** | 1.2.0 | 지도 연동 |
| **Recharts** | 2.15.4 | 차트 라이브러리 |

### AI/ML (EMB)

| 기술 | 버전 | 용도 |
|------|------|------|
| **NVIDIA CUDA** | 11.8 | GPU 가속 |
| **cuDNN** | 8 | 딥러닝 라이브러리 |
| **PyTorch** | - | 딥러닝 프레임워크 |
| **YOLOv8** | - | 객체 탐지 |
| **LaneATT** | - | 차선 탐지 |
| **OpenCV** | - | 영상 처리 |

### Infrastructure

| 기술 | 버전 | 용도 |
|------|------|------|
| **Docker** | 24.x | 컨테이너화 |
| **Docker Compose** | v2 | 오케스트레이션 |
| **Nginx** | Alpine | 리버스 프록시/웹서버 |
| **Jenkins** | - | CI/CD 파이프라인 |
| **AWS S3** | - | 파일 스토리지 |
| **GitLab** | - | 코드 저장소 |

### Development

| 도구 | 용도 |
|------|------|
| **ESLint** | 코드 린팅 (Frontend) |
| **Prettier** | 코드 포맷팅 |
| **Pytest** | 유닛 테스트 (Backend) |
| **Playwright** | E2E 테스트 (Frontend) |
| **Husky** | Git Hooks |

---


## 📁 프로젝트 구조

```
S13P31A302/
├── back/                       # Backend (FastAPI)
│   ├── app/
│   │   ├── main.py            # 애플리케이션 엔트리포인트
│   │   ├── database.py        # DB 연결 설정
│   │   ├── models.py          # SQLAlchemy 모델
│   │   ├── routers/           # API 라우터
│   │   │   ├── auth.py        # 인증 API
│   │   │   ├── violations.py # 위반 내역 API
│   │   │   ├── dashboards.py # 대시보드 API
│   │   │   └── notices.py    # 공지사항 API
│   │   ├── schemas/           # Pydantic 스키마
│   │   ├── services/          # 비즈니스 로직
│   │   ├── utils/             # 유틸리티 함수
│   │   │   ├── auth_utils.py # JWT 인증
│   │   │   ├── redis_utils.py# Redis 캐싱
│   │   │   └── mqtt_manager.py# MQTT 통신
│   │   ├── schedulers/        # 스케줄링 작업
│   │   └── socket_server.py  # Socket.IO 서버
│   ├── migrations/            # Alembic 마이그레이션
│   ├── cctv_mapping/          # CCTV 매핑 데이터
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── alembic.ini
│   └── seed_dummy.py         # 시드 데이터 스크립트
│
├── front/                     # Frontend (React)
│   ├── src/
│   │   ├── api/              # API 클라이언트
│   │   ├── components/       # React 컴포넌트
│   │   │   ├── common/       # 공통 컴포넌트
│   │   │   ├── features/     # 기능별 컴포넌트
│   │   │   ├── layouts/      # 레이아웃
│   │   │   └── ui/           # UI 컴포넌트
│   │   ├── pages/            # 페이지 컴포넌트
│   │   │   ├── auth/         # 로그인
│   │   │   ├── dashboard/    # 대시보드
│   │   │   ├── search/       # 검색
│   │   │   └── video-qr/     # QR 공유
│   │   ├── hooks/            # Custom Hooks
│   │   ├── stores/           # Zustand 스토어
│   │   ├── lib/              # 라이브러리 설정
│   │   ├── router/           # 라우팅
│   │   └── types/            # TypeScript 타입
│   ├── public/               # 정적 파일
│   ├── Dockerfile
│   ├── package.json
│   ├── vite.config.ts
│   └── nginx.conf            # Frontend Nginx 설정
│
├── emb/                       # AI Pipeline (Edge)
│   ├── ai/                   # AI 모델
│   │   └── v2/
│   │       ├── models/       # 모델 정의
│   │       ├── pipeline/     # 추론 파이프라인
│   │       ├── config/       # 설정 파일
│   │       └── scripts/      # 실행 스크립트
│   ├── src/
│   │   ├── camera/           # 카메라 캡처
│   │   ├── processing/       # 영상 처리
│   │   └── storage/          # S3 업로드
│   ├── mqtt/                 # MQTT 통신
│   ├── Dockerfile
│   └── requirements.txt
│
├── nginx/                     # Nginx 설정
│   └── conf.d/
│       ├── default.conf      # 메인 설정
│       └── service-env.inc   # Blue/Green 전환
│
├── exec/                      # 포팅 문서
│   └── 포팅매뉴얼.md
│
├── docker-compose.yml        # Docker Compose 설정
├── Jenkinsfile              # CI/CD 파이프라인
├── .env                     # 환경 변수 (gitignore)
├── .gitignore
└── README.md                # 본 문서
```

---

## 💻 개발 가이드

### 브랜치 전략

```
master (main)
  ├── develop
  │   ├── feature/auth-improvement
  │   ├── feature/dashboard-redesign
  │   └── feature/new-violation-type
  ├── hotfix/security-patch
  └── release/v1.0.0
```

- **master**: 프로덕션 배포 브랜치
- **develop**: 개발 통합 브랜치
- **/dev***: 기능 개발 브랜치

### 코드 스타일

#### Backend (Python)

```bash
# 코드 포맷팅
black back/

# 린팅
flake8 back/

# 타입 체크
mypy back/
```

#### Frontend (TypeScript)

```bash
cd front

# 린팅
npm run lint

# 자동 수정
npm run lint:fix

# 포맷팅
npm run format
```

---

## 🎬 데모

### 스크린샷

#### 1. 대시보드
![Dashboard](exec/images/dashboard.gif)

실시간 위반 통계, 지역별 분포, 시간대별 추이를 한눈에 확인할 수 있습니다.

#### 2. 위반 내역 리스트
![Violation List](exec/images/violation-list.gif)

전체 위반 내역을 페이지네이션으로 확인하고, 각 항목의 기본 정보를 조회할 수 있습니다.

#### 3. 위반 내역 상세 정보
![Violation Detail](exec/images/violation-detail.gif)

위반 장면 이미지, 차량 번호판, 위반 시각 등 상세 정보를 확인할 수 있습니다.

#### 4. 위반 코드 검색
![Violation Search](exec/images/violation-search.gif)

위반 코드, 날짜, 위반 유형 등 다양한 조건으로 검색이 가능합니다.

#### 5. 위반 영상 확인
![Violation Video](exec/images/violation-video.gif)

위반 당시의 전체 영상을 재생하고 다운로드할 수 있습니다.

#### 6. 위반자 QR 검색
![QR Search](exec/images/qr-search.gif)

QR 코드를 통해 특정 위반 내역에 빠르게 접근할 수 있습니다.

#### 7. QR 영상 확인
![QR Video](exec/images/qr-video.gif)

QR 코드로 공유된 위반 영상을 모바일에서 바로 확인할 수 있습니다.

---

## 🌟 주요 특징

### 1. 무중단 배포 (Blue/Green Deployment)

- 서비스 중단 없이 새 버전 배포
- 롤백 시간 최소화 (5초 이내)
- 헬스체크 기반 자동 전환

### 2. 실시간 통신 (WebSocket)

- Socket.IO 기반 양방향 통신
- 위반 발생 시 즉시 대시보드 업데이트
- 브라우저 알림 지원

### 3. 확장 가능한 아키텍처

- 마이크로서비스 지향 설계
- Docker 컨테이너 기반
- 수평 확장 가능 (로드 밸런싱)

### 4. 보안

- JWT 토큰 기반 인증
- HTTPS/WSS 암호화 통신
- 경찰서별 권한 분리
- SQL Injection 방어 (ORM 사용)

### 5. 모니터링 및 로깅

- 구조화된 로그 (JSON)
- APScheduler 기반 스케줄링
- Redis 캐싱으로 성능 최적화
- 헬스체크 엔드포인트

---

## 📝 문서

- **포팅 매뉴얼**: [exec/포팅매뉴얼.md](exec/포팅매뉴얼.md)
- **시연 시나리오**: [exec/시연시나리오.md](exec/포팅매뉴얼.md)

---

## 🤝 기여 방법

### 기여 가이드라인

- 코드 스타일 가이드 준수
- 테스트 코드 작성
- 커밋 메시지 컨벤션 따르기
- Pull Request에 상세한 설명 작성

---

## 👥 팀

**SSAFY 13기 자율프로젝트 - A302팀**

| 이름 | 역할 | GitHub |
|------|------|--------|
| 구하린 | 팀장, Backend 개발 | [@gaaona](https://github.com/gaaona) |
| 김진효 | Frontend 개발, 디자인 | [@ppnyoong9](https://github.com/ppnyoong9) |
| 조현아 | AI 개발 | [@hynacho0810](https://github.com/hyunacho0810) |
| 이상용 | DevOps, Backend 개발 | [@leeSsang96](https://github.com/leeSsang96) |
| 강수민 | Embedded  | [@Xiumin1714](https://github.com/Xiumin1714) |
| 이상민 | Backend 개발  | [@strangem1n](https://github.com/strangem1n) |

---


## 🙏 감사의 말

- SSAFY(삼성청년SW·AI아카데미) 교육 지원
- 모든 기여자분들께 감사드립니다

---

## 📧 연락처

프로젝트 관련 문의:

- **이메일**: lgoda14@naver.com


---

<div align="center">

**Made with ❤️ by SSAFY A302 Team**

[⬆ Back to Top](#-road-cop)

</div>
