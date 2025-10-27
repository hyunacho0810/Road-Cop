# AI 학습 환경 설정 가이드

## 필수 요구사항
- **Python 3.10 또는 3.11** (3.13 ❌)
- CUDA 지원 GPU (학습 시)

---

## 단계별 설치

### 1. Python 3.11 설치

#### Windows
1. https://www.python.org/downloads/ 접속
2. **Python 3.11.9** 다운로드
3. 설치 시 **"Add Python to PATH"** 반드시 체크 ✅
4. Install 클릭

#### 설치 확인
```bash
py -3.11 --version
# 출력: Python 3.11.9 (또는 3.11.x)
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

```bash
# pip 업그레이드
python -m pip install --upgrade pip

# PyTorch CUDA 버전 설치
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# 나머지 패키지
pip install -r requirements.txt
```

---

### 4. 설치 확인

```bash
python -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA available: {torch.cuda.is_available()}')"
```

**예상 출력**:
```
PyTorch: 2.x.x+cu118
CUDA available: True  (GPU 있을 때)
```

---

## 다음 단계

설치 완료 후 [QUICKSTART.md](training/QUICKSTART.md) 참조!
