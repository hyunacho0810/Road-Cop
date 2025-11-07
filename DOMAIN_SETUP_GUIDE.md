# 🌐 roadcop.store 도메인 설정 가이드

## ✅ 완료된 작업

### 1. 가비아 DNS 설정 (완료)
- 도메인: `roadcop.store`
- A 레코드: EC2 퍼블릭 IP 연결

### 2. Nginx 설정 업데이트 (완료)
```nginx
server_name roadcop.store www.roadcop.store k13a302.p.ssafy.io localhost;
```

---

## 📝 EC2에서 해야 할 작업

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

### Step 4: 도메인 테스트

```bash
# 1. HTTP 접근 테스트
curl http://roadcop.store
curl http://www.roadcop.store

# 2. API 테스트
curl http://roadcop.store/api/health
curl http://roadcop.store/health

# 3. 브라우저에서 접근
# http://roadcop.store
# http://www.roadcop.store
```

---

## 🔒 HTTPS 설정 (강력 권장!)

### 왜 HTTPS가 필요한가?

1. **보안**: 데이터 암호화
2. **신뢰성**: 브라우저 경고 없음
3. **SEO**: 검색 순위 향상
4. **기능**: 일부 브라우저 API는 HTTPS 필수
5. **무료**: Let's Encrypt 무료 인증서

### Let's Encrypt 설정 방법

#### 방법 1: Certbot 사용 (권장)

**Step 1: Certbot 설치**

```bash
# Ubuntu에서
sudo apt update
sudo apt install certbot python3-certbot-nginx -y
```

**Step 2: 인증서 발급**

```bash
# Nginx 컨테이너 임시 중지
docker stop nginxserver

# Certbot으로 인증서 발급
sudo certbot certonly --standalone -d roadcop.store -d www.roadcop.store

# 이메일 입력 (인증서 만료 알림용)
# 약관 동의 (Y)
# 뉴스레터 구독 (선택)

# 인증서 위치:
# /etc/letsencrypt/live/roadcop.store/fullchain.pem
# /etc/letsencrypt/live/roadcop.store/privkey.pem
```

**Step 3: Nginx HTTPS 설정**

`nginx/conf.d/default.conf`에 추가:

```nginx
# HTTP → HTTPS 리다이렉트
server {
    listen 80;
    listen [::]:80;
    server_name roadcop.store www.roadcop.store;
    
    location / {
        return 301 https://$server_name$request_uri;
    }
}

# HTTPS 서버
server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name roadcop.store www.roadcop.store;
    
    # SSL 인증서
    ssl_certificate /etc/letsencrypt/live/roadcop.store/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/roadcop.store/privkey.pem;
    
    # SSL 설정
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    
    # 기존 location 블록들...
    location /health { ... }
    location /api/health { ... }
    location /api/ { ... }
    location / { ... }
}
```

**Step 4: Nginx 컨테이너 재시작**

```bash
# 인증서 디렉토리를 Nginx 컨테이너에 마운트
docker run -d \
  --name nginxserver \
  --network app-network \
  -p 80:80 \
  -p 443:443 \
  -v $(pwd)/nginx/conf.d:/etc/nginx/conf.d:ro \
  -v /etc/letsencrypt:/etc/letsencrypt:ro \
  nginx:alpine

# 설정 테스트
docker exec nginxserver nginx -t

# Nginx 리로드
docker exec nginxserver nginx -s reload
```

**Step 5: 자동 갱신 설정**

```bash
# Certbot 자동 갱신 테스트
sudo certbot renew --dry-run

# Cron job 추가 (매일 자동 갱신 시도)
sudo crontab -e

# 다음 줄 추가:
0 3 * * * certbot renew --quiet --post-hook "docker exec nginxserver nginx -s reload"
```

---

#### 방법 2: Docker Compose로 통합 (고급)

**docker-compose.yml에 Certbot 추가:**

```yaml
services:
  certbot:
    image: certbot/certbot
    volumes:
      - ./certbot/conf:/etc/letsencrypt
      - ./certbot/www:/var/www/certbot
    entrypoint: "/bin/sh -c 'trap exit TERM; while :; do certbot renew; sleep 12h & wait $${!}; done;'"
```

---

## 🎯 도메인 설정 체크리스트

### DNS 설정 (가비아)
- [x] A 레코드: `roadcop.store` → EC2 IP
- [ ] A 레코드: `www.roadcop.store` → EC2 IP (선택)
- [ ] CNAME: `www` → `roadcop.store` (대안)

### Nginx 설정
- [x] `server_name`에 도메인 추가
- [ ] HTTPS 설정 (권장)
- [ ] HTTP → HTTPS 리다이렉트 (권장)

### 테스트
- [ ] `http://roadcop.store` 접속
- [ ] `http://www.roadcop.store` 접속
- [ ] `http://roadcop.store/api/health` 테스트
- [ ] `https://roadcop.store` 접속 (HTTPS 설정 후)

### 카카오맵 API
- [ ] 카카오 개발자 콘솔에 도메인 추가
  - `http://roadcop.store`
  - `https://roadcop.store` (HTTPS 설정 후)

---

## 🔍 문제 해결

### 문제 1: 도메인 접속 안 됨

**원인:**
- DNS 전파 대기 중 (최대 48시간, 보통 1-2시간)
- 가비아 DNS 설정 오류

**확인:**
```bash
# DNS 조회
nslookup roadcop.store
dig roadcop.store

# 예상 출력:
# roadcop.store. 300 IN A 13.125.x.x
```

**해결:**
- DNS 전파 대기
- 가비아 DNS 설정 재확인

### 문제 2: www.roadcop.store 안 됨

**원인:**
- www 서브도메인 DNS 설정 누락

**해결:**
```
가비아 DNS 관리:
1. A 레코드 추가
   호스트: www
   값: EC2 퍼블릭 IP

또는

2. CNAME 레코드 추가
   호스트: www
   값: roadcop.store
```

### 문제 3: HTTPS 인증서 발급 실패

**원인:**
- 포트 80이 막혀있음
- 도메인이 EC2 IP를 가리키지 않음

**해결:**
```bash
# 1. 방화벽 확인
sudo ufw status
sudo ufw allow 80
sudo ufw allow 443

# 2. DNS 확인
nslookup roadcop.store

# 3. Nginx 중지 후 재시도
docker stop nginxserver
sudo certbot certonly --standalone -d roadcop.store
```

---

## 📊 현재 vs 변경 후

### 현재 (HTTP만)

```
사용자 입력: roadcop.store
    ↓
DNS: roadcop.store → EC2 IP
    ↓
HTTP 요청 (포트 80)
    ↓
Nginx: server_name 매칭
    ↓
프론트엔드/백엔드 서빙
```

### HTTPS 설정 후 (권장)

```
사용자 입력: roadcop.store
    ↓
DNS: roadcop.store → EC2 IP
    ↓
HTTP 요청 (포트 80)
    ↓
Nginx: HTTP → HTTPS 리다이렉트
    ↓
HTTPS 요청 (포트 443)
    ↓
SSL/TLS 암호화
    ↓
프론트엔드/백엔드 서빙
```

---

## 🎯 권장 설정 순서

### 1단계: HTTP 설정 (지금)
```bash
# Nginx server_name 업데이트
git pull
docker cp nginx/conf.d/default.conf nginxserver:/etc/nginx/conf.d/
docker exec nginxserver nginx -s reload

# 테스트
curl http://roadcop.store
```

### 2단계: HTTPS 설정 (다음)
```bash
# Certbot 설치 및 인증서 발급
sudo apt install certbot python3-certbot-nginx -y
docker stop nginxserver
sudo certbot certonly --standalone -d roadcop.store -d www.roadcop.store

# Nginx HTTPS 설정 추가
# (위의 "방법 1: Certbot 사용" 참고)

# Nginx 재시작
docker start nginxserver
```

### 3단계: 카카오맵 API 도메인 추가
```
카카오 개발자 콘솔:
1. 앱 선택
2. 플랫폼 → Web
3. 사이트 도메인 추가:
   - http://roadcop.store
   - https://roadcop.store
```

---

## 💡 추가 팁

### 1. 도메인 별칭 (선택)

여러 도메인을 동시에 사용하려면:

```nginx
server_name roadcop.store www.roadcop.store k13a302.p.ssafy.io;
```

모두 같은 사이트로 연결됩니다.

### 2. 메인 도메인으로 리다이렉트 (선택)

www를 메인 도메인으로 리다이렉트:

```nginx
# www 제거
server {
    server_name www.roadcop.store;
    return 301 https://roadcop.store$request_uri;
}

# 메인 서버
server {
    server_name roadcop.store;
    # ...
}
```

### 3. 서브도메인 추가 (미래)

나중에 서브도메인 추가 가능:

```
api.roadcop.store → 백엔드 전용
admin.roadcop.store → 관리자 페이지
```

---

## 🎉 완료 후 확인사항

- [ ] `http://roadcop.store` 접속 성공
- [ ] `http://www.roadcop.store` 접속 성공
- [ ] `http://k13a302.p.ssafy.io` 여전히 작동
- [ ] API 호출 정상 작동
- [ ] 카카오맵 정상 표시
- [ ] CCTV 정상 표시
- [ ] HTTPS 인증서 발급 (선택)
- [ ] 자동 갱신 설정 (선택)

---

**지금 당장 필요한 것: Nginx 설정 업데이트만!**
**나중에 추가: HTTPS 설정 (강력 권장)**

궁금한 점이 있으면 언제든 물어보세요! 🚀

