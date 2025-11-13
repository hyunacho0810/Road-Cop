# ========================================
# Stage 1: Build Stage
# ========================================
FROM node:22-alpine AS builder

# 작업 디렉토리 설정
WORKDIR /app

# package.json과 package-lock.json 복사 (캐싱 최적화)
COPY package*.json ./

# 의존성 설치
RUN npm ci --legacy-peer-deps

# 소스 코드 복사 (.env 파일은 .dockerignore로 제외됨)
COPY . .

# 빌드 시 환경변수 설정 (docker-compose에서 주입)
ARG VITE_API_BASE_URL=/api
ARG VITE_CCTV_URL
ARG VITE_KAKAO_MAP_API_KEY

# ARG를 ENV로 변환하여 빌드 시 사용
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL
ENV VITE_CCTV_URL=$VITE_CCTV_URL
ENV VITE_KAKAO_MAP_API_KEY=$VITE_KAKAO_MAP_API_KEY

# 프로덕션 빌드 (ENV 변수를 읽어서 번들에 포함)
RUN npm run build

# ========================================
# Stage 2: Production Stage
# ========================================
FROM nginx:alpine

# wget 설치 (healthcheck용)
RUN apk add --no-cache wget

# Nginx 설정 파일 복사
COPY nginx.conf /etc/nginx/conf.d/default.conf

# 빌드된 정적 파일을 Nginx 서빙 디렉토리로 복사
COPY --from=builder /app/dist /usr/share/nginx/html

# 포트 노출
EXPOSE 80

# 헬스체크 추가
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD wget --quiet --tries=1 --spider http://localhost/ || exit 1

# Nginx 실행
CMD ["nginx", "-g", "daemon off;"]

