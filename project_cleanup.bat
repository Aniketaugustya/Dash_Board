@echo off
echo ========================================
echo  Soil Analysis Pro - Project Cleanup
echo ========================================
echo.

echo [1/5] Cleaning Python cache files...
cd backend
for /d /r . %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d"
del /s /q *.pyc 2>nul
echo ✅ Python cache cleaned

echo [2/5] Checking backend dependencies...
call venv\Scripts\activate
python -c "import server; print('✅ Backend dependencies OK')" 2>nul || echo "❌ Backend has import issues"

echo [3/5] Cleaning frontend cache...
cd ..\frontend
if exist node_modules\.cache rd /s /q node_modules\.cache 2>nul
echo ✅ Frontend cache cleaned

echo [4/5] Running enhanced features test...
cd ..\backend
call venv\Scripts\activate
echo Running test suite...
python test_enhanced_features.py

echo [5/5] Project structure summary...
echo.
echo BACKEND STRUCTURE:
echo ├── server.py (Main API server)
echo ├── services/
echo │   ├── weather_service.py (Weather forecasting)
echo │   ├── location_service.py (Location & geocoding)
echo │   ├── crop_recommendation_service.py (Crop suggestions)
echo │   └── fertilizer_recommendation_service.py (Fertilizer plans)
echo ├── ml_models/
echo │   └── enhanced_ml_model.py (18-feature ML model)
echo └── test_enhanced_features.py (Test suite)
echo.
echo FRONTEND STRUCTURE:
echo ├── src/
echo │   ├── components/
echo │   │   └── WeatherDashboard.jsx (Weather display)
echo │   ├── pages/
echo │   │   └── ComprehensiveAnalysis.jsx (Full analysis page)
echo │   └── chatbot/ (AI chatbot system)
echo.
echo ========================================
echo  Cleanup Complete!
echo ========================================
echo.
echo Use 'start_enhanced.bat' to launch the application
echo Visit http://localhost:8000/docs for API documentation
echo.
pause