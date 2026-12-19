$ErrorActionPreference = "Stop"
Write-Host "Starting PostgreSQL with Docker Compose..."
docker compose up -d db
Write-Host "PostgreSQL started. Start the API in one terminal and frontend in another."
Write-Host "Backend: cd backend; .\.venv\Scripts\Activate.ps1; uvicorn app.main:app --reload"
Write-Host "Frontend: cd frontend; npm run dev"
