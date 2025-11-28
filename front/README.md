# Road-Cop Frontend

엣지 디바이스 기반 비정상주행 자동 탐지 AI CCTV 서비스의 프론트엔드 애플리케이션입니다.

## 📋 목차

- [기술 스택](#기술-스택)
- [주요 기능](#주요-기능)
- [프로젝트 구조](#프로젝트-구조)
- [시작하기](#시작하기)
- [환경 변수](#환경-변수)
- [스크립트](#스크립트)
- [개발 가이드](#개발-가이드)

## 🛠 기술 스택

### Core
- **React 19.1.1** - 웹 프레임워크
- **TypeScript 5.9.3** - 타입 안정성
- **Vite 7.1.7** - 빌드 도구

### 상태 관리 & 데이터 페칭
- **TanStack Query 5.90.5** - 서버 상태 관리
- **Zustand 5.0.8** - 클라이언트 상태 관리

### UI/UX
- **Tailwind CSS 4.1.16** - CSS 프레임워크
- **Shadcn** - 설치형 UI 라이브러리
  - **Lucide React** - 아이콘 라이브러리
  - **Recharts 2.15.4** - 차트 라이브러리

### 라우팅 & 네비게이션
- **React Router DOM 7.9.4** - 클라이언트 사이드 라우팅

### 통신
- **Axios 1.12.2** - HTTP 클라이언트
- **Socket.io Client 4.8.1** - 실시간 통신

### 기타
- **React Kakao Maps SDK** - 카카오맵 연동
- **Zod 4.1.12** - 스키마 검증

## ✨ 주요 기능

### 1. 대시보드
- 실시간 CCTV 지도 표시 (카카오맵)
- 위반 내역 통계 및 차트 시각화
- CCTV별 위반 내역 조회
- 실시간 WebSocket을 통한 위반 이벤트 수신

### 2. 위반 내역 관리
- CCTV별 위반 내역 리스트 조회
- 위반 상세 정보 모달
- 페이지네이션 지원

### 3. 검색
- 고지서 번호로 위반 정보 검색
- 위반 상세 정보 및 미디어 파일 조회

### 4. 영상 QR 코드
- QR 코드를 통한 위반 영상 조회

### 5. 인증
- 경찰서 코드 기반 로그인
- JWT 토큰 기반 인증

## 📁 프로젝트 구조

```
src/
├── api/              # API 클라이언트
│   ├── auth.ts       # 인증 API
│   ├── dashboard.ts  # 대시보드 API
│   ├── search.ts     # 검색 API
│   └── violations.ts # 위반 내역 API
│
├── components/       # 컴포넌트
│   ├── common/       # 공통 컴포넌트
│   ├── features/     # 기능별 컴포넌트
│   ├── layouts/      # 레이아웃 컴포넌트
│   └── ui/           # UI 기본 컴포넌트
│
├── hooks/            # 커스텀 훅
│   └── queries/      # React Query 훅
│
├── lib/              # 유틸리티 라이브러리
│   ├── queryClient.ts # React Query 설정
│   └── socket.ts     # Socket.io 설정
│
├── pages/            # 페이지 컴포넌트
│   ├── auth/         # 인증 페이지
│   ├── dashboard/    # 대시보드 페이지 
│   ├── search/       # 검색 페이지 (*v2_대시보드 통합)
│   └── video-qr/     # 영상 QR 페이지
│
├── router/           # 라우팅 설정
│   └── routes/       # 라우트 정의
│
├── stores/           # Zustand 스토어
│   ├── authStore.ts  # 인증 상태
│   └── dashboardSocketStore.ts # Socket 상태
│
├── types/            # TypeScript 타입 정의
│   ├── dto.ts        # DTO 타입
│   └── schema.ts    # Zod 스키마
│
└── utils/            # 유틸리티 함수
```

## 🚀 시작하기

### 필수 요구사항
- Node.js 18 이상
- npm 또는 yarn

### 설치

```bash
# 의존성 설치
npm install
```

### 개발 서버 실행

```bash
npm run dev
```

개발 서버는 기본적으로 `http://localhost:5173`에서 실행됩니다.

### 프로덕션 빌드

```bash
npm run build
```

빌드된 파일은 `dist/` 디렉토리에 생성됩니다.

### 빌드 미리보기

```bash
npm run preview
```

## 🔐 환경 변수

프로젝트 루트에 `.env` 파일을 생성하고 다음 변수들을 설정하세요:

```env
# API Base URL
VITE_API_BASE_URL=http://localhost:8080

# 카카오맵 API 키
VITE_KAKAO_MAP_API_KEY=your_kakao_map_api_key

# Socket.io 서버 URL
VITE_SOCKET_URL=http://localhost:8080
```

## 📜 스크립트

```bash
# 개발 서버 실행
npm run dev

# 프로덕션 빌드
npm run build

# 빌드 미리보기
npm run preview

# 린트 검사
npm run lint

# 린트 자동 수정
npm run lint:fix

# 코드 포맷팅
npm run format

# 타입 체크 및 빌드
npm run check
```

## 💻 개발 가이드

### 코드 스타일
- **ESLint**와 **Prettier**를 사용하여 코드 스타일을 통일합니다
- 커밋 전에 자동으로 린트와 포맷팅이 실행됩니다 (Husky + lint-staged)

### 경로 별칭
- `@/`는 `src/` 디렉토리를 가리킵니다
- 예: `@/components/common/Header` → `src/components/common/Header`

### 상태 관리
- **서버 상태**: TanStack Query 사용
- **클라이언트 상태**: Zustand 사용
- **실시간 데이터**: Socket.io + Zustand

### 컴포넌트 구조
- `components/common/`: 재사용 가능한 공통 컴포넌트
- `components/features/`: 특정 기능에 특화된 컴포넌트
- `components/ui/`: Shadcn UI 컴포넌트 

### 타입 정의
- API 응답 타입은 `types/dto.ts`에 정의
- Zod 스키마는 `types/schema.ts`에 정의

## 🔧 개발 도구

### React Query DevTools
개발 환경에서 React Query DevTools가 자동으로 활성화됩니다.
`src/main.tsx`에서 비활성화할 수 있습니다.


## 📝 라이선스

이 프로젝트는 SSAFY(삼성 소프트웨어 AI 아카데미) 프로젝트입니다.
