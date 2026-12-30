@echo off
REM Launch the Custom ReAct Engine Web UI (Flask)
if exist "%~dp0venv\Scripts\python.exe" (
    "%~dp0venv\Scripts\python.exe" "%~dp0app.py"
) else (
    "C:\Users\Boss\AppData\Local\Programs\Python\Python312\python.exe" "%~dp0app.py"
)
