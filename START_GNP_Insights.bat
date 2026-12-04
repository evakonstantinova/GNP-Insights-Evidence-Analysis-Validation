@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Creating project virtual environment...
    py -3.13 -m venv .venv
    if errorlevel 1 (
        echo Python 3.13 launcher was not found. Trying default Python...
        python -m venv .venv
        if errorlevel 1 (
            echo Could not create virtual environment. Install Python 3.11 or newer and try again.
            pause
            exit /b 1
        )
    )
)

call ".venv\Scripts\activate.bat"
if errorlevel 1 (
    echo Could not activate .venv.
    pause
    exit /b 1
)

echo Installing project dependencies...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo Dependency installation failed. Check your internet connection and Python installation.
    pause
    exit /b 1
)

if not exist ".env" (
    copy ".env.example" ".env" >nul
    echo Created .env. Add your OpenAI API key there to enable AI features.
)

echo.
echo Starting GNP Insights...
python -m streamlit run app.py
pause
