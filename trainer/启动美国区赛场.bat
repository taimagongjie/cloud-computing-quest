@echo off
cd /d "%~dp0"
title AWS GameDay us-east-1
pwsh -NoLogo -ExecutionPolicy Bypass -File "%~dp0scripts\start.ps1"
if errorlevel 1 (echo. & echo Startup failed. See runtime\logs for details. & pause)
