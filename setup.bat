@echo off
echo ========================================
echo   Soil Analysis Pro - Setup Script
echo ========================================

echo.
echo Setting up Python backend...
cd backend

echo Creating virtual environment...
python -m venv venv

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing Python dependencies...
pip install -r requirements.txt

echo.
echo Setting up React frontend...
cd ..\frontend

echo Installing Node.js dependencies...
npm install

echo.
echo ========================================
echo Setup completed successfully!
echo ========================================
echo.
echo Next steps:
echo 1. Configure your environment files (.env)
echo 2. Start MongoDB service
echo 3. Run start.bat to launch the application
echo.
pause