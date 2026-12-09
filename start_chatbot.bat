@echo off
REM Erasmus Helper - Rijeka: double-click this file to start the chatbot.
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
    echo Python is not installed. Please install it from https://www.python.org/downloads/
    echo During the installation, tick "Add python.exe to PATH". Then double-click this file again.
    pause
    exit /b
)
echo Installing what the chatbot needs (only slow the first time)...
py -m pip install --quiet -r requirements.txt
echo Starting the chatbot. Your browser will open. Keep this window open while you use it.
py -m streamlit run app.py
pause
