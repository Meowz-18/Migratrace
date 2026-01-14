@echo off
echo ==========================================
echo      Migra-Trace 2026 - Setup & Run
echo ==========================================

echo [1/3] Checking dependencies...
pip install -r requirements.txt

echo.
echo [2/3] Running Data Pipeline...
python src/main.py

echo.
echo [3/3] Launching Dashboard...
echo Press Ctrl+C to stop the consolidated server.
streamlit run dashboard/app.py

pause
