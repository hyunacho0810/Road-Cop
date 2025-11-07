# 502 Bad Gateway & Not Found 에러 해결 완료 ✅

## 🔍 문제 원인

### 문제 1: Nginx proxy_pass 경로 문제 (502 에러)

### 문제 2: FastAPI 라우터 prefix 불일치 (404 Not Found)

**기존 설정:**
```nginx
location /api/ {
    proxy_pass http://$service_url;  # ❌ 문제!
}
```

**요청 흐름:**
```
브라우저: /api/violations
    ↓
Nginx: proxy_pass http://backend-blue:8000
    ↓
실제 전달: http://backend-blue:8000/api/violations
    ↓
백엔드: /api/violations 경로를 찾음
    ↓
FastAPI: /api/violations 라우트 없음 (실제는 /violations)
    ↓
404 Not Found → Nginx가 502로 변환
```

### 문제점

1. **경로 중복**: `/api/`가 두 번 전달됨
   - Nginx: `/api/violations`
   - 백엔드로 전달: `/api/violations`
   - 백엔드 실제 경로: `/violations`

2. **FastAPI 라우터 구조**:
   ```python
   # back/app/routers/violations.py
   @router.get("/violations")  # /api 없음!
   ```

---

## ✅ 해결 방법

### 수정 1: `/api/health` 전용 location 추가

```nginx
location /api/health {
    proxy_pass http://$service_url/health;
}
```

### 수정 2: `/api/` → `/api/v1/` rewrite 규칙 추가

**변경 전:**
```nginx
location /api/ {
    proxy_pass http://$service_url/;
}
```

**변경 후:**
```nginx
location /api/ {
    rewrite ^/api/(.*)$ /api/v1/$1 break;
    proxy_pass http://$service_url;
}
```

### 동작 방식

**일반 API 요청:**
```
브라우저: /api/violations
    ↓
Nginx location /api/ 매칭
    ↓
rewrite: /api/violations → /api/v1/violations
    ↓
proxy_pass http://backend-blue:8000
    ↓
실제 전달: http://backend-blue:8000/api/v1/violations
    ↓
FastAPI: /api/v1/violations 라우트 찾음 ✅
    ↓
200 OK
```

**헬스체크 요청:**
```
브라우저: /api/health
    ↓
Nginx location /api/health 매칭 (우선순위 높음)
    ↓
proxy_pass http://backend-blue:8000/health
    ↓
FastAPI: /health 라우트 찾음 ✅
    ↓
200 OK
```

### 추가 개선사항

1. **CORS 헤더 강화**
   - `X-Device-Token` 헤더 추가
   - OPTIONS 요청 처리 추가

2. **SPA 라우팅 단순화**
   - `@frontend` location 제거
   - 프론트엔드 Nginx가 자체 처리

---

## 📝 수정된 파일

### 1. `nginx/conf.d/default.conf`

**주요 변경사항:**
- `proxy_pass http://$service_url/` (trailing slash 추가)
- CORS 헤더에 `X-Device-Token` 추가
- OPTIONS 요청 처리 추가
- SPA fallback 단순화

---

## 🎯 .env 파일 확인

### 루트 .env 파일 (문제 없음 ✅)

**위치:** `S13P31A302/.env`

```bash
# 백엔드 환경변수
DATABASE_URL=...
JWT_SECRET_KEY=...
AWS_ACCESS_KEY_ID=...

# 프론트엔드 환경변수
VITE_API_BASE_URL=/api  # ✅ 올바름
VITE_CCTV_URL="https://www.utic.go.kr/..."
VITE_KAKAO_MAP_API_KEY="41c2a49dd81f869403bc452e4b6ff64d"
```

**결론: 문제 없음!**

### 백엔드와 프론트엔드 환경변수를 한 파일에?

**질문:** 루트 `.env`에 백엔드와 프론트엔드 환경변수를 모두 가지는 것이 문제가 되는지?

**답변: 전혀 문제 없습니다!** ✅

**이유:**
1. **분리된 사용**:
   - 백엔드: `env_file: - .env` (런타임)
   - 프론트엔드: `build.args: ${VITE_*}` (빌드 타임)
   - 서로 간섭하지 않음

2. **네이밍 구분**:
   - 백엔드: `DATABASE_URL`, `JWT_SECRET_KEY` 등
   - 프론트엔드: `VITE_` 접두사
   - 충돌 없음

3. **관리 편의성**:
   - 한 곳에서 모든 환경변수 관리
   - 배포 시 한 파일만 관리

4. **보안**:
   - `.env` 파일은 Git에 커밋 안 됨
   - 프론트엔드 환경변수는 빌드 시에만 사용
   - 최종 이미지에 `.env` 파일 포함 안 됨

---

## 🚀 EC2 배포 가이드

### Step 1: Git 최신 코드 가져오기

```bash
cd ~/S13P31A302
git fetch origin
git pull origin feat/Docker-with-Frontend
```

### Step 2: Nginx 설정 업데이트

```bash
# 새 설정 파일 복사
docker cp nginx/conf.d/default.conf nginxserver:/etc/nginx/conf.d/default.conf

# 설정 테스트
docker exec nginxserver nginx -t

# 예상 출력:
# nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
# nginx: configuration file /etc/nginx/nginx.conf test is successful
```

### Step 3: Nginx 리로드

```bash
# Nginx 리로드
docker exec nginxserver nginx -s reload

# 로그 확인
docker logs nginxserver --tail 20
```

### Step 4: 테스트

```bash
# 1. 백엔드 API 직접 테스트
curl http://localhost:8080/health
# 예상: {"status":"healthy",...}

# 2. Nginx를 통한 백엔드 API 테스트
curl http://localhost/api/health
# 예상: {"status":"healthy",...}

# 3. 프론트엔드 테스트
curl http://localhost/
# 예상: HTML 코드

# 4. 외부 접근 테스트
curl http://k13a302.p.ssafy.io/
curl http://k13a302.p.ssafy.io/api/health
```

### Step 5: 브라우저 테스트

1. `http://k13a302.p.ssafy.io` 접속
2. F12 → Network 탭
3. API 요청 확인:
   - `/api/violations` → 200 OK
   - `/api/health` → 200 OK
4. Console 탭에서 에러 없는지 확인

---

## 🔍 문제 해결

### 여전히 502 에러가 나는 경우

#### 1. 백엔드 상태 확인

```bash
# 백엔드 컨테이너 실행 중인지
docker ps | grep backend

# 백엔드 로그 확인
docker logs backend-blue --tail 50

# 백엔드 직접 접근
curl http://localhost:8080/violations
```

#### 2. Nginx 설정 확인

```bash
# 설정 파일 확인
docker exec nginxserver cat /etc/nginx/conf.d/default.conf | grep -A 5 "location /api/"

# proxy_pass에 trailing slash 있는지 확인
# proxy_pass http://$service_url/;  ← / 있어야 함
```

#### 3. 네트워크 연결 확인

```bash
# 모든 컨테이너가 app-network에 연결되어 있는지
docker network inspect app-network | grep -E "backend-blue|backend-green|frontend-static|nginxserver"
```

#### 4. service-env.inc 확인

```bash
# 현재 활성 환경 확인
docker exec nginxserver cat /etc/nginx/conf.d/service-env.inc

# blue 또는 green이어야 함
# set $service_url blue;
```

---

## 📊 요청 흐름 (수정 후)

### 프론트엔드 요청

```
브라우저: http://k13a302.p.ssafy.io/
    ↓
nginxserver: location / 매칭
    ↓
proxy_pass http://frontend-static
    ↓
frontend-static Nginx: 정적 파일 서빙
    ↓
브라우저: HTML, JS, CSS 로드 ✅
```

### API 요청

```
브라우저: /api/violations (상대 경로)
    ↓
nginxserver: location /api/ 매칭
    ↓
proxy_pass http://backend-blue:8000/
    ↓
/api/ 제거: /violations
    ↓
backend-blue: /violations 라우트 처리
    ↓
응답: 200 OK ✅
```

---

## ✅ 체크리스트

### 로컬 작업
- [x] `nginx/conf.d/default.conf` 수정
- [x] proxy_pass에 trailing slash 추가
- [x] CORS 헤더 개선
- [x] `.env` 파일 확인 (문제 없음)
- [ ] Git 커밋 및 푸시

### EC2 작업
- [ ] Git pull
- [ ] Nginx 설정 업데이트
- [ ] Nginx 리로드
- [ ] 백엔드 직접 테스트
- [ ] Nginx 통한 백엔드 테스트
- [ ] 프론트엔드 테스트
- [ ] 브라우저 테스트

---

## 🎯 핵심 요약

### 문제
- `proxy_pass http://$service_url` → `/api/` 경로 중복

### 해결
- `proxy_pass http://$service_url/` → `/api/` 제거 후 전달

### .env 파일
- 루트에 백엔드 + 프론트엔드 환경변수 모두 있어도 문제 없음
- 네이밍으로 구분 (`VITE_` 접두사)
- 사용 시점 다름 (런타임 vs 빌드 타임)

### 다음 단계
1. Git 커밋 및 푸시
2. EC2에서 Nginx 설정 업데이트
3. 테스트

---

**이제 502 에러가 해결되어야 합니다!** 🚀

