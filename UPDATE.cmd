@echo off
call "%~dp0INSTALL.cmd" --update %*
exit /b %errorlevel%
