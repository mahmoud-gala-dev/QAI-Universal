@echo off
call "%~dp0INSTALL.cmd" --uninstall %*
exit /b %errorlevel%
