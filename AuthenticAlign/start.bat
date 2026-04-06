@echo off
echo =======================================================
echo           🚀 Starting AuthenticAlign... 🚀
echo =======================================================
echo.

call venv\Scripts\activate.bat

echo Starting FastAPI Backend (Port 8000)...
start cmd /k "cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000"

echo Starting Streamlit Frontend...
cd frontend
streamlit run app.py
