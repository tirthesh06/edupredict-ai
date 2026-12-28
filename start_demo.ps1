# Launch EduPredict AI Backend & Frontend for Local Demo
Write-Host "Starting EduPredict AI Backend (http://127.0.0.1:8000)..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'd:\EDUPREDICT AI\edupredict-ai\backend'; python -m uvicorn app.main:app --host 127.0.0.1 --port 8000"
Start-Sleep -Seconds 2
Write-Host "Starting EduPredict AI Frontend (http://localhost:5173)..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'd:\EDUPREDICT AI\edupredict-ai\frontend'; npm run dev"
