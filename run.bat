@echo off
echo ========================================
echo     BAMANE CASHEW v3
echo     Inventory Management System
echo     Sangli 416416, Maharashtra
echo ========================================
echo.
echo Installing dependencies...
pip install -r requirements.txt
echo.
echo Starting Flask application...
echo.
echo Dashboard will open at: http://localhost:5000
echo.
echo Press Ctrl+C to stop the application
echo.
python app.py
pause
