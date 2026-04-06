@echo off
echo =======================================================
echo          🛠️ AuthenticAlign Project Setup 🛠️
echo =======================================================
echo.

echo [1/4] Creating Virtual Environment...
python -m venv venv
call venv\Scripts\activate.bat

echo [2/4] Installing Backend Modules (NLP, FastAPI, ChromaDB)...
pip install -r backend\requirements.txt

echo [3/4] Installing Frontend Modules (Streamlit, Plotly)...
pip install -r frontend\requirements.txt

echo [4/4] Fetching spaCy Language Model...
python -m spacy download en_core_web_sm

echo.
echo =======================================================
echo ✅ Setup Complete! You can now run the app using start.bat
echo =======================================================
