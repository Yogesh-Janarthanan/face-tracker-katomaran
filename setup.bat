@echo off
REM Face Tracker Setup Script for Windows

echo ==========================================
echo Face Tracking System - Setup Script
echo ==========================================
echo.

echo Checking Python version...
python --version
echo.

echo Creating virtual environment...
python -m venv venv
echo.

echo Activating virtual environment...
call venv\Scripts\activate.bat
echo.

echo Upgrading pip...
python -m pip install --upgrade pip
echo.

echo Installing dependencies...
pip install -r requirements.txt
echo.

echo Creating directory structure...
if not exist "logs\entries" mkdir logs\entries
if not exist "output" mkdir output
echo.

echo ==========================================
echo Setup Complete!
echo ==========================================
echo.
echo Next steps:
echo 1. Download the test video and save as 'video.mp4'
echo 2. Activate the virtual environment: venv\Scripts\activate
echo 3. Run the system: python main.py
echo.
echo For RTSP stream: python main.py --video rtsp://your-stream-url
echo.

pause