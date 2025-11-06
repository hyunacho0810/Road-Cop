# 프론트엔드 배포 가이드

## 📋 작성된 파일 목록

### 1. `front/Dockerfile`
- **목적**: 프론트엔드를 Docker 이미지로 빌드
- **구조**: Multi-stage 빌드 (Node.js 빌드 → Nginx 서빙)
- **특징**:
  - Stage 1: Node.js 20 alpine으로 빌드
  - Stage 2: Nginx alpine으로 정적 파일 서빙
  - 환경변수 `VITE_API_BASE_URL=/api` 설정

### 2. `front/nginx.conf`
- **목적**: 프론트엔드 컨테이너 내부 Nginx 설정
- **기능**:
  - 정적 파일 서빙
  - SPA 라우팅 처리 (React Router)
  - Gzip 압축
  - 정적 파일 캐싱

### 3. `front/.dockerignore`
- **목적**: Docker 빌드 시 불필요한 파일 제외
- **제외 항목**: node_modules, dist, .git, 로그 파일 등

### 4. `docker-compose.yml` (수정)
- **추가 내용**: `frontend` 서비스
- **설정**:
  - 컨테이너 이름: `frontend-static`
  - 네트워크: `app-network`
  - 헬스체크 포함
  - 포트 매핑 없음 (Nginx를 통해서만 접근)

### 5. `nginx/conf.d/default.conf` (수정)
- **변경 내용**:
  - `/api/` → 백엔드 (Blue-Green)
  - `/docs`, `/health` → 백엔드
  - `/` → 프론트엔드 (`frontend-static`)
  - SPA 라우팅 fallback 추가

---

## 🏗️ 아키텍처

```
외부 요청 (포트 80)
    ↓
nginxserver (기존 Nginx 컨테이너)
    ↓
┌─────────────────┬──────────────────┐
│   /api/, /docs  │        /         │
│   /health       │                  │
│       ↓         │        ↓         │
│  Blue-Green     │   frontend-static│
│  (backend)      │   (React SPA)    │
└─────────────────┴──────────────────┘
         ↓
    postgres-db
```

### 요청 라우팅

| 경로 | 대상 | 설명 |
|------|------|------|
| `/` | `frontend-static` | React 앱 |
| `/api/*` | `backend-blue/green` | API 요청 |
| `/docs` | `backend-blue/green` | API 문서 |
| `/health` | `backend-blue/green` | 헬스체크 |

---

## 🧪 로컬 테스트 (Phase 3)

### Step 1: 프론트엔드만 빌드

```bash
# 프론트엔드 이미지 빌드
docker-compose build frontend

# 빌드 성공 확인
docker images | grep frontend
```

**예상 결과:**
```
s13p31a302_frontend   latest   abc123...   2 minutes ago   50MB
```

### Step 2: Docker Compose 설정 검증

```bash
# 설정 파일 문법 검사
docker-compose config

# 오류가 없어야 함
```

### Step 3: 프론트엔드 컨테이너 시작

```bash
# 프론트엔드만 시작
docker-compose up -d frontend

# 상태 확인
docker ps | grep frontend

# 로그 확인
docker logs frontend-static
```

**예상 로그:**
```
/docker-entrypoint.sh: Configuration complete; ready for start up
```

### Step 4: 백엔드 여전히 작동하는지 확인

```bash
# 백엔드 직접 접근
curl http://localhost:8080/health
curl http://localhost:8081/health

# 예상 응답: {"status":"healthy",...}
```

### Step 5: Nginx 설정 업데이트 (로컬)

```bash
# 로컬 Nginx 컨테이너가 있다면
docker cp nginx/conf.d/default.conf nginx:/etc/nginx/conf.d/

# 설정 테스트
docker exec nginx nginx -t

# Nginx 리로드
docker exec nginx nginx -s reload
```

**로컬에 Nginx가 없다면 이 단계는 EC2에서만 수행**

### Step 6: 로컬 테스트

```bash
# 프론트엔드 접근 (Nginx를 통해)
curl http://localhost/

# HTML이 반환되어야 함
# <html>... <div id="root"></div> ...</html>

# 백엔드 API 접근
curl http://localhost/api/health
curl http://localhost/docs
```

---

## ✅ 로컬 테스트 체크리스트

- [ ] `docker-compose build frontend` 성공
- [ ] `docker-compose config` 오류 없음
- [ ] `docker-compose up -d frontend` 성공
- [ ] `docker ps | grep frontend` → 실행 중
- [ ] `docker logs frontend-static` → 에러 없음
- [ ] `curl http://localhost:8080/health` → 200 OK (백엔드 Blue)
- [ ] `curl http://localhost:8081/health` → 200 OK (백엔드 Green)
- [ ] `curl http://localhost/` → HTML 반환 (프론트엔드)
- [ ] `curl http://localhost/api/health` → 200 OK (백엔드 API)
- [ ] `curl http://localhost/docs` → 200 OK (API 문서)

---

## 🚀 EC2 배포 (Phase 4-5)

### 사전 준비

```bash
# EC2 접속
ssh ubuntu@your-ec2-ip

# 프로젝트 디렉토리로 이동
cd ~/S13P31A302

# 현재 설정 백업
mkdir -p ~/backup-$(date +%Y%m%d-%H%M%S)
cp docker-compose.yml ~/backup-$(date +%Y%m%d-%H%M%S)/
cp -r nginx/conf.d ~/backup-$(date +%Y%m%d-%H%M%S)/
docker ps > ~/backup-$(date +%Y%m%d-%H%M%S)/containers.txt
```

### Step 1: 새 브랜치 가져오기

```bash
# 원격 브랜치 업데이트
git fetch origin

# 새 브랜치로 체크아웃
git checkout feat/Docker-with-Frontend
git pull origin feat/Docker-with-Frontend

# 변경사항 확인
git status
ls front/
cat front/Dockerfile
```

### Step 2: 프론트엔드 빌드

```bash
# 프론트엔드 이미지 빌드
docker-compose build frontend

# 빌드 시간: 약 3-5분 소요
# 성공 확인
docker images | grep frontend
```

### Step 3: 프론트엔드 컨테이너 시작

```bash
# 프론트엔드 시작
docker-compose up -d frontend

# 상태 확인
docker ps | grep frontend

# 로그 확인 (에러 없어야 함)
docker logs frontend-static

# 헬스체크 확인 (30초 대기 후)
sleep 30
docker ps | grep frontend
# STATUS에 (healthy) 표시되어야 함
```

### Step 4: 백엔드 정상 작동 확인

```bash
# 백엔드 직접 접근
curl http://localhost:8080/health
curl http://localhost:8081/health

# Nginx를 통한 백엔드 접근
curl http://localhost/health
curl http://localhost/docs

# 모두 200 OK 응답이어야 함
```

### Step 5: 네트워크 연결 확인

```bash
# frontend-static이 app-network에 연결되어 있는지 확인
docker network inspect app-network | grep -A 5 "frontend-static"

# nginxserver도 연결되어 있는지 확인
docker network inspect app-network | grep -A 5 "nginxserver"
```

### Step 6: Nginx 설정 업데이트

```bash
# 새 설정 파일 복사
docker cp nginx/conf.d/default.conf nginxserver:/etc/nginx/conf.d/default.conf

# 설정 테스트
docker exec nginxserver nginx -t

# 성공하면 리로드
docker exec nginxserver nginx -s reload

# 로그 확인
docker logs nginxserver --tail 20
```

### Step 7: 전체 테스트

```bash
# 프론트엔드 접근
curl http://localhost/

# HTML이 반환되어야 함
# <html>... <div id="root"></div> ...</html>

# 백엔드 API 접근
curl http://localhost/api/health
# 또는
curl http://localhost/health

# API 문서 접근
curl http://localhost/docs
```

### Step 8: 외부 접근 테스트

```bash
# 외부 도메인으로 접근
curl http://k13a302.p.ssafy.io/

# 브라우저에서 접근
# http://k13a302.p.ssafy.io
```

**브라우저에서 확인:**
1. 프론트엔드 페이지가 보이는지
2. 개발자 도구 → 네트워크 탭
3. API 호출이 `/api/`로 가는지
4. 응답이 정상인지

---

## 🔧 문제 해결

### 문제 1: 프론트엔드 빌드 실패

**증상:**
```
ERROR: failed to solve: process "/bin/sh -c npm run build" did not complete successfully
```

**원인:**
- Node.js 버전 문제
- 의존성 설치 실패
- 메모리 부족

**해결:**
```bash
# 빌드 로그 자세히 확인
docker-compose build frontend --no-cache --progress=plain

# 메모리 부족이면 swap 추가 또는 EC2 인스턴스 업그레이드
```

### 문제 2: 프론트엔드 컨테이너가 시작 안 됨

**증상:**
```
docker ps | grep frontend
# 아무것도 안 나옴
```

**해결:**
```bash
# 로그 확인
docker logs frontend-static

# 컨테이너 재시작
docker restart frontend-static

# 여전히 안 되면 재생성
docker-compose up -d --force-recreate frontend
```

### 문제 3: Nginx가 frontend-static을 찾지 못함

**증상:**
```
docker exec nginxserver nginx -t
# nginx: [emerg] host not found in upstream "frontend-static"
```

**원인:** frontend-static이 app-network에 연결 안 됨

**해결:**
```bash
# 네트워크 연결
docker network connect app-network frontend-static

# Nginx 재시작
docker restart nginxserver

# 10초 대기
sleep 10

# 다시 테스트
docker exec nginxserver nginx -t
```

### 문제 4: 프론트는 되는데 백엔드 API 안 됨

**증상:** 프론트 페이지는 보이지만 API 호출 실패

**원인:**
- API 엔드포인트 설정 오류
- CORS 문제
- Nginx 라우팅 문제

**해결:**
```bash
# 브라우저 개발자 도구에서 네트워크 탭 확인
# API 호출 URL이 /api/로 시작하는지 확인

# Nginx 로그 확인
docker logs nginxserver --tail 50

# 백엔드 로그 확인
docker logs backend-blue --tail 50
```

### 문제 5: 모든 것이 망가짐

**긴급 복구:**
```bash
# 1. 모든 컨테이너 중지
docker-compose down

# 2. 백업에서 설정 복구
cp ~/backup-YYYYMMDD-HHMMSS/docker-compose.yml .
cp -r ~/backup-YYYYMMDD-HHMMSS/conf.d nginx/

# 3. 원래 브랜치로 복구
git checkout feat/Docker
git reset --hard origin/feat/Docker

# 4. 백엔드만 재시작
docker-compose up -d postgres backend-blue backend-green
docker restart nginxserver

# 5. 확인
curl http://localhost/health
curl http://localhost/docs
```

---

## 📊 배포 후 모니터링

### 컨테이너 상태 확인

```bash
# 모든 컨테이너 상태
docker ps

# 리소스 사용량
docker stats frontend-static backend-blue backend-green postgres-db nginxserver

# 로그 실시간 확인
docker logs -f frontend-static
docker logs -f backend-blue
docker logs -f nginxserver
```

### 헬스체크 확인

```bash
# 프론트엔드
curl http://localhost/

# 백엔드
curl http://localhost/api/health
curl http://localhost/health

# API 문서
curl http://localhost/docs
```

### 네트워크 확인

```bash
# app-network 상태
docker network inspect app-network

# 연결된 컨테이너 확인
docker network inspect app-network | grep "Name"
```

---

## 🎯 다음 단계

### 1. 프론트엔드 환경변수 추가 (필요시)

현재는 빌드 시 `/api`로 고정되어 있습니다.
런타임에 변경하려면 추가 설정이 필요합니다.

### 2. 프론트엔드 배포 스크립트 작성

백엔드는 Blue-Green 배포를 사용하지만,
프론트엔드는 단순 재배포 스크립트를 만들 수 있습니다.

```bash
# deploy-frontend.sh (예시)
#!/bin/bash
docker-compose build frontend
docker-compose up -d --force-recreate frontend
docker logs frontend-static --tail 20
```

### 3. CI/CD 파이프라인 구축

Jenkins 또는 GitLab CI로 자동 배포 설정

---

## 📝 주의사항

1. **백엔드 먼저 확인**: 프론트 배포 전/후 항상 백엔드 정상 작동 확인
2. **단계별 진행**: 한 번에 하나씩, 각 단계마다 테스트
3. **백업 필수**: 배포 전 항상 현재 설정 백업
4. **로그 확인**: 문제 발생 시 로그부터 확인
5. **롤백 준비**: 문제 발생 시 즉시 이전 버전으로 복구

---

## ✨ 성공 기준

- [ ] 프론트엔드 페이지가 브라우저에서 보임
- [ ] 백엔드 API 호출이 정상 작동
- [ ] `/docs` API 문서 접근 가능
- [ ] Blue-Green 배포 여전히 작동
- [ ] 외부 도메인으로 접근 가능
- [ ] 개발자 도구에서 에러 없음

---

**문제가 발생하면 이 가이드의 "문제 해결" 섹션을 참고하거나, 백업에서 복구하세요!**

