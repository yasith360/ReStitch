@echo off
cd /d "%~dp0"
if not exist .env (
  echo Please copy .env.example to .env and add your Supabase credentials first.
  pause
  exit /b 1
)
if not exist .venv py -m venv .venv
call .venv\Scripts\activate
py -m pip install -r requirements.txt
py app.py
pause
