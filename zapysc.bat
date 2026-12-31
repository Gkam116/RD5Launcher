@echo off
cd /d "%~dp0"
python patch_v3.py
python rd5_launcher.py
pause