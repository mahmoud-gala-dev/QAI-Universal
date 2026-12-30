@echo off
setlocal
cd /d "%~dp0"
python -m qai_validation %*
