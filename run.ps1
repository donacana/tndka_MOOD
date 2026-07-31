$ErrorActionPreference = "Stop"

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host ".env 파일을 생성했습니다."
}

docker compose up --build -d
Write-Host ""
Write-Host "Frontend : http://localhost:5173"
Write-Host "Backend  : http://localhost:8000/docs"
Write-Host "n8n      : http://localhost:5678"
