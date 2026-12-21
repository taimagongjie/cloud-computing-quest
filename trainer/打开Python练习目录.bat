@echo off
set "VSCODE=%LOCALAPPDATA%\Programs\Microsoft VS Code\bin\code.cmd"
if exist "%VSCODE%" (
  start "" "%VSCODE%" "%~dp0python_lab"
) else (
  code "%~dp0python_lab"
)
