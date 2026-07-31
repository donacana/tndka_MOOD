$ErrorActionPreference = "Stop"
docker compose down -v --remove-orphans
Write-Host "컨테이너와 DB/n8n/업로드 볼륨을 모두 삭제했습니다."
