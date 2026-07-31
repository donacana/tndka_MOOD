$ErrorActionPreference = "Stop"
docker compose down
Write-Host "프로젝트를 종료했습니다. DB 데이터는 볼륨에 유지됩니다."
