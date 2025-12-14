# Crypto Fractal Frontend

## 소개
이 프로젝트는 가상화폐 시장의 프랙탈 패턴을 분석하고 AI(Gemini)를 통해 예측 인사이트를 제공하는 웹 애플리케이션의 프론트엔드입니다.

## 기술 스택
- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Charting**: TradingView Lightweight Charts
- **State/API**: React Hooks, Axios

## 설치 및 실행

1. 의존성 설치:
   ```bash
   npm install
   ```

2. 개발 서버 실행:
   ```bash
   npm run dev
   ```

3. 빌드:
   ```bash
   npm run build
   ```

## 기능 설명
1. **차트 시각화**: `Lightweight Charts`를 사용하여 고성능 캔들/라인 차트를 렌더링합니다.
2. **패턴 분석 요청**: 사용자가 차트에서 "현재 구간 분석하기" 버튼을 클릭하면, 최근 50개의 데이터를 백엔드로 전송합니다.
3. **AI 결과 표시**: 백엔드에서 계산된 유사한 과거 패턴(Top Candidates)과 Gemini AI가 생성한 시장 예측 보고서를 한국어로 표시합니다.

## 디렉토리 구조
- `src/app`: Next.js App Router 페이지
- `src/components`: UI 컴포넌트 (`ChartComponent`, `ResultPanel`)
- `src/lib`: API 통신 유틸리티
