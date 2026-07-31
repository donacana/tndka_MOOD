# n8n workflow

`mood-curator.json`은 다음 흐름을 제공합니다.

1. `POST /webhook/mood-curator`로 Base64 이미지 JSON 수신
2. FastAPI의 `/api/v1/analyses/base64` 호출
3. 분석 결과를 프론트엔드에 그대로 반환

Docker Compose 시작 시 워크플로를 자동 import합니다. n8n 버전이나 기존 볼륨 상태에 따라 비활성 상태로 보이면 `http://localhost:5678`에서 워크플로를 열고 **Active**를 한 번 켜십시오.
