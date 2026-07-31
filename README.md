# Night Shelf — n8n Mood Curator

이미지를 업로드하면 밝기·채도·색온도·공간감과 Mock 오브젝트를 분석하고, 무라카미 하루키 작품의 **테마**와 매칭한 뒤 독자적인 감성 문장과 재즈 3곡을 추천하는 로컬 실행 프로젝트입니다.

> 실제 소설 원문은 저작권 보호를 위해 포함하지 않습니다. 또한 특정 생존 작가의 문체를 직접 모사하지 않고, 도시적 고독·초현실적 경계·재즈적 리듬 같은 높은 수준의 특징만 활용합니다.

## 1. 고정 기술 스택

- Frontend: React 19 + Vite + Nginx
- Backend: FastAPI + SQLAlchemy + Pillow
- DB: PostgreSQL 16
- Workflow: n8n
- Default mode: Mock 분석
- Optional mode: Generic external AI HTTP endpoint

## 2. 전체 구조

```text
n8n-mood-curator/
├─ .env.example
├─ docker-compose.yml
├─ run.ps1
├─ stop.ps1
├─ reset.ps1
├─ Makefile
├─ README.md
├─ backend/
│  ├─ Dockerfile
│  ├─ requirements.txt
│  ├─ app/
│  │  ├─ main.py
│  │  ├─ core/config.py
│  │  ├─ db/base.py
│  │  ├─ db/session.py
│  │  ├─ models/analysis.py
│  │  ├─ schemas/analysis.py
│  │  ├─ repositories/analysis_repository.py
│  │  ├─ services/image_features.py
│  │  ├─ services/catalog.py
│  │  ├─ services/curator.py
│  │  ├─ services/external_ai.py
│  │  ├─ services/analysis_service.py
│  │  ├─ api/router.py
│  │  ├─ api/routes/health.py
│  │  ├─ api/routes/analyses.py
│  │  ├─ data/works.json
│  │  ├─ data/music.json
│  │  └─ prompts/system_prompt.txt
│  └─ tests/test_curator.py
├─ frontend/
│  ├─ Dockerfile
│  ├─ nginx.conf
│  ├─ package.json
│  ├─ vite.config.js
│  ├─ index.html
│  └─ src/
│     ├─ main.jsx
│     ├─ App.jsx
│     ├─ styles.css
│     ├─ api/client.js
│     └─ components/
│        ├─ Icon.jsx
│        ├─ UploadPanel.jsx
│        ├─ ResultView.jsx
│        └─ HistoryDrawer.jsx
├─ n8n/
│  ├─ README.md
│  └─ workflows/mood-curator.json
├─ scripts/validate_project.py
└─ sample/demo-night-window.png
```

이 구조와 파일명은 프로젝트 기준으로 고정합니다.

## 3. 가장 빠른 실행

### Windows PowerShell

```powershell
cd n8n-mood-curator
Copy-Item .env.example .env
./run.ps1
```

또는 직접 실행:

```powershell
docker compose up --build -d
```

### 접속 주소

- Frontend: http://localhost:5173
- Backend Swagger: http://localhost:8000/docs
- Backend Health: http://localhost:8000/health
- n8n: http://localhost:5678

첫 실행은 이미지 다운로드와 패키지 설치 때문에 시간이 조금 걸릴 수 있습니다. 그 사이 컴퓨터가 생각하는 척 팬을 돌립니다.

## 4. 테스트 순서

1. `http://localhost:5173` 접속
2. `sample/demo-night-window.png` 업로드
3. 처리 경로를 **직접 API**로 둔 채 `분위기 큐레이션` 클릭
4. 이미지 키워드, 작품 매칭, 감성 문장, 재즈 3곡 확인
5. 우측 상단 `기록 보기`에서 PostgreSQL 저장 결과 확인
6. 처리 경로를 **n8n**으로 변경해 같은 이미지 재분석

### API 직접 테스트

```powershell
curl.exe -X POST "http://localhost:8000/api/v1/analyses/upload" `
  -H "accept: application/json" `
  -H "Content-Type: multipart/form-data" `
  -F "image=@sample/demo-night-window.png"
```

기록 조회:

```powershell
curl.exe http://localhost:8000/api/v1/analyses
```

DB 접속:

```powershell
docker exec -it mood-curator-db psql -U tndka -d mydb
```

SQL:

```sql
SELECT id, original_filename, analysis_mode, matched_work_title, created_at
FROM analyses
ORDER BY created_at DESC;
```

## 5. Mock 모드

`.env` 기본값:

```env
ANALYSIS_MODE=mock
```

Mock 모드는 외부 API 키가 전혀 없어도 동작합니다.

- Pillow로 평균 밝기, 채도, 색온도, 대비, 화면 비율 계산
- 파일명과 이미지 해시로 오브젝트를 안정적으로 추정
- 작품·음악 JSON 카탈로그와 태그 점수 매칭
- 분석 결과를 PostgreSQL에 저장

Mock 오브젝트는 실제 객체 탐지 모델이 아니라 데모용 추정값입니다. 화면과 API 결과에도 분석 모드가 표시됩니다.

## 6. 외부 AI 모드

`.env` 수정:

```env
ANALYSIS_MODE=external
GENERIC_AI_API_URL=https://your-ai-endpoint.example/analyze
GENERIC_AI_API_KEY=your-key
```

백엔드는 다음 JSON을 외부 엔드포인트로 보냅니다.

```json
{
  "system_prompt": "...",
  "image_base64": "...",
  "mime_type": "image/jpeg",
  "fallback_result": {},
  "response_format": "json"
}
```

응답은 Mock 결과와 같은 구조이거나 아래처럼 `result` 안에 들어가면 됩니다.

```json
{
  "result": {
    "mode": "external",
    "keywords": [],
    "objects": [],
    "moods": [],
    "metrics": {},
    "work": {},
    "curated_line": "",
    "music": []
  }
}
```

호출 실패나 스키마 불일치가 발생하면 자동으로 `mock-fallback`으로 전환합니다.

## 7. n8n 흐름

```text
React
  └─ POST /n8n-webhook/mood-curator
       └─ n8n Webhook
            └─ POST backend:8000/api/v1/analyses/base64
                 └─ PostgreSQL 저장
            └─ Respond to Webhook
```

Docker Compose 시작 시 워크플로 JSON을 자동 import합니다. 기존 `n8n_data` 볼륨이나 n8n 버전 차이 때문에 워크플로가 비활성이라면 n8n 화면에서 `Mood Curator - Image Analysis`를 열고 **Active**를 켜십시오.

## 8. 종료와 초기화

일반 종료, 데이터 유지:

```powershell
./stop.ps1
```

또는:

```powershell
docker compose down
```

DB, 업로드, n8n 데이터를 포함한 완전 초기화:

```powershell
./reset.ps1
```

## 9. 로그 확인

전체:

```powershell
docker compose logs -f
```

개별 서비스:

```powershell
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f n8n
docker compose logs -f db
```

## 10. 자주 발생하는 오류

### `port is already allocated`

5432, 5173, 5678, 8000 중 하나가 이미 사용 중입니다. `.env`의 포트를 변경합니다.

```env
POSTGRES_PORT=5433
FRONTEND_PORT=5174
N8N_PORT=5679
BACKEND_PORT=8001
```

컨테이너 내부 주소는 바꾸지 않아도 됩니다.

### PostgreSQL 인증 실패

기존 볼륨에는 예전 계정 정보가 남습니다. 개발 데이터가 필요 없으면:

```powershell
docker compose down -v
docker compose up --build -d
```

### n8n 버튼에서 404

- n8n 컨테이너가 실행 중인지 확인
- n8n 화면에서 워크플로가 Active인지 확인
- 먼저 직접 API 모드로 백엔드 기능 확인

```powershell
docker compose ps
docker compose logs n8n
```

### 이미지 업로드 413

기본 최대 크기는 10MB입니다. `.env`의 `MAX_UPLOAD_MB`와 `frontend/nginx.conf`의 `client_max_body_size`를 함께 변경합니다.

### 외부 AI 설정 후에도 Mock 결과

외부 호출에 실패하면 안전하게 Mock으로 돌아갑니다. 응답의 `analysis_mode`가 `mock-fallback`인지 확인하고 백엔드 로그를 봅니다.

### 프론트 화면은 뜨는데 API가 실패

```powershell
curl.exe http://localhost:8000/health
docker compose logs backend
```

## 11. 로컬 문법 검사

프로젝트에 포함된 가벼운 검증기:

```powershell
python scripts/validate_project.py
```

Docker 이미지 전체 빌드 검증:

```powershell
docker compose build
```

백엔드 테스트:

```powershell
docker compose run --rm backend pytest -q
```

프론트 빌드:

```powershell
docker compose build frontend
```

## 12. 핵심 API

| Method | Path | 설명 |
|---|---|---|
| GET | `/health` | 서버·DB 상태 |
| POST | `/api/v1/analyses/upload` | Multipart 이미지 분석 |
| POST | `/api/v1/analyses/base64` | n8n용 Base64 분석 |
| GET | `/api/v1/analyses` | 최근 분석 목록 |
| GET | `/api/v1/analyses/{id}` | 단일 분석 결과 |
| DELETE | `/api/v1/analyses/{id}` | 결과 및 이미지 삭제 |

## 13. 프로젝트 확장 지점

- 실제 비전 모델 연결: `backend/app/services/external_ai.py`
- 작품 카탈로그: `backend/app/data/works.json`
- 음악 카탈로그: `backend/app/data/music.json`
- 시스템 프롬프트: `backend/app/prompts/system_prompt.txt`
- 프론트 디자인: `frontend/src/styles.css`와 `frontend/src/components/`

백엔드 구조는 단순하게 유지했고, 프론트는 컴포넌트 단위로 분리해 디자인 변경 범위를 좁혔습니다.
