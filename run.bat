@echo off
start "Server" venv\Scripts\python.exe -m uvicorn main:app
timeout /t 4
start "Simulator" venv\Scripts\python.exe sim.py
start http://127.0.0.1:8000/map