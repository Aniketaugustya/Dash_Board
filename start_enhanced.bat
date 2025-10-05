@echo off
echo ========================================
echo  Soil Analysis Pro - Enhanced Version
echo ========================================
echo.

echo [1/4] Checking Python environment...
cd backend
if not exist venv\ (
    echo Creating virtual environment...
    python -m venv venv
)

echo [2/4] Activating virtual environment and installing dependencies...
call venv\Scripts\activate
pip install -r requirements.txt --quiet

echo [3/4] Starting backend server...
echo Backend will be available at: http://localhost:8000
echo API Documentation at: http://localhost:8000/docs
echo.
start "Backend Server" cmd /k "venv\Scripts\activate && python server.py"

echo [4/4] Starting frontend development server...
cd ..\frontend

echo Installing frontend dependencies (if needed)...
if not exist node_modules\ (
    npm install
)

echo Frontend will be available at: http://localhost:3000
echo.
start "Frontend Server" cmd /k "npm start"

echo.
echo ========================================
echo  Both servers are starting...
echo ========================================
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
echo API Docs: http://localhost:8000/docs
echo.
echo Features Available:
echo - Weather Forecasting
echo - Enhanced ML Model (18 features)
echo - Crop Recommendations
echo - Fertilizer Recommendations 
echo - Location-based Analysis
echo - Comprehensive Dashboard
echo.
echo Press any key to close this window...
pause > nul