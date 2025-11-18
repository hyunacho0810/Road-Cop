# ========================================
# Stage 1: Base Image with CUDA Support
# ========================================
FROM nvidia/cuda:11.8.0-cudnn8-runtime-ubuntu22.04

# 작업 디렉토리 설정
WORKDIR /app

# 환경변수 설정
ENV PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive \
    TZ=Asia/Seoul

# 시스템 패키지 업데이트 및 필수 패키지 설치
RUN apt-get update && apt-get install -y \
    python3.10 \
    python3-pip \
    python3-dev \
    libgl1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    wget \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Python 심볼릭 링크 생성
RUN ln -s /usr/bin/python3 /usr/bin/python

# pip 업그레이드
RUN pip install --no-cache-dir --upgrade pip

# ========================================
# Stage 2: Install Python Dependencies
# ========================================

# AI 모델 requirements 복사 및 설치
COPY ai_models/requirements.txt /app/ai_models_requirements.txt
RUN pip install --no-cache-dir -r /app/ai_models_requirements.txt

# EMB requirements 복사 및 설치
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# ========================================
# Stage 3: Copy Application Code
# ========================================

# 전체 EMB 코드 복사
COPY . /app/emb/

# 데이터 디렉토리 생성
RUN mkdir -p /app/emb/data/logs \
    /app/emb/data/outputs/images \
    /app/emb/data/outputs/videos \
    /app/emb/data/outputs/violations \
    /app/emb/data/temp

# 권한 설정
RUN chmod -R 755 /app/emb

# Python 경로 설정
ENV PYTHONPATH=/app:$PYTHONPATH

# ========================================
# Stage 4: Runtime Configuration
# ========================================

# 포트 노출 (필요시)
# EXPOSE 8000

# 헬스체크
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
  CMD python -c "import sys; sys.exit(0)" || exit 1

# 실행 명령어 (기본: 통합 파이프라인)
CMD ["python", "-m", "emb.scripts.run_integrated"]

