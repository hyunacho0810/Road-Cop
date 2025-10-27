# AI 학습 환경 설정 가이드

## 필수 요구사항
- **Python 3.10 또는 3.11** (3.13 ❌)
- CUDA 지원 GPU (학습 시)

---

## 단계별 설치

### 1. Python 3.11 설치

#### Windows
1. https://www.python.org/downloads/ 접속
2. **Python 3.11.10** 다운로드
3. 설치 시 **"Add Python to PATH"** 반드시 체크 ✅
4. Install 클릭

#### 설치 확인
```bash
py -3.11 --version
# 출력: Python 3.11.10 (또는 3.11.x)
```

---

### 2. 가상환경 생성

```bash
# ai 폴더로 이동
cd ai

# Python 3.11로 가상환경 생성
py -3.11 -m venv venv

# 가상환경 활성화
# Git Bash
source venv/Scripts/activate

# PowerShell
.\venv\Scripts\activate

# CMD
venv\Scripts\activate.bat
```

**활성화 확인**:
- 터미널 프롬프트 앞에 `(venv)` 표시
- `python --version` 입력 시 Python 3.11.x 출력

---

### 3. 패키지 설치

#### 3-1. pip 업그레이드
```bash
python -m pip install --upgrade pip
```

#### 3-2. PyTorch 설치 (CUDA 버전)
```bash
# CUDA 11.8 버전 (RTX 30/40 시리즈)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# 또는 CUDA 12.1 버전 (최신 GPU)
# pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# CPU 버전만 필요한 경우 (데이터 변환용)
# pip install torch torchvision torchaudio
```

#### 3-3. 나머지 패키지 설치
```bash
pip install -r requirements.txt
```

---

### 4. 설치 확인

#### PyTorch CUDA 확인
```bash
python -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA available: {torch.cuda.is_available()}'); print(f'CUDA version: {torch.version.cuda}')"
```

**예상 출력**:
```
PyTorch: 2.1.0+cu118
CUDA available: True
CUDA version: 11.8
```

#### Ultralytics 확인
```bash
python -c "from ultralytics import YOLO; print('YOLOv8 OK')"
```

---

### 5. WandB 설정 (선택)

```bash
wandb login
```

1. https://wandb.ai/authorize 접속
2. API 키 복사
3. 터미널에 붙여넣기

---

## 문제 해결

### "py -3.11" 명령어가 안 됨

Python 3.11 설치 확인:
```bash
# 모든 Python 버전 확인
py --list

# Python 3.11이 없다면 재설치 필요
```

### CUDA 설치 안 됨

NVIDIA GPU 드라이버 확인:
```bash
nvidia-smi
```

출력에서 CUDA Version 확인 후 해당 버전의 PyTorch 설치

### 패키지 설치 오류

가상환경 재생성:
```bash
# 가상환경 비활성화
deactivate

# 기존 가상환경 삭제
rm -rf venv

# 재생성
py -3.11 -m venv venv
source venv/Scripts/activate
pip install --upgrade pip
```

---

## 다음 단계

설치 완료 후:

1. **데이터 변환**
   ```bash
   cd training/scripts
   python dataset_converter.py
   ```

2. **Baseline 학습**
   ```bash
   python train_abnormal.py
   ```

3. **전처리 실험**
   ```bash
   python run_experiments.py --mode single --preset none
   ```

자세한 내용은 [QUICKSTART.md](QUICKSTART.md) 참조!
