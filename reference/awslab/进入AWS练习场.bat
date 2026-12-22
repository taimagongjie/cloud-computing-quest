@echo off
chcp 65001 >nul
cd /d "%~dp0"
pwsh -NoLogo -NoExit -ExecutionPolicy Bypass -File "%~dp0awslab.ps1" shell
