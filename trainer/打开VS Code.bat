@echo off
chcp 65001 >nul
set "VSCODE=%LOCALAPPDATA%\Programs\Microsoft VS Code\bin\code.cmd"
if exist "%VSCODE%" (
  start "" "%VSCODE%" "%~dp0"
) else (
  code "%~dp0"
)
