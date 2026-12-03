@echo off
setlocal
title Install FileSearchManager V3 shortcut
set "DEST=%LOCALAPPDATA%\FileSearchManagerV3"
if not exist "%~dp0Start_V3.bat" (
    echo Extract the ZIP fully before running this installer.
    pause
    exit /b 1
)
if not exist "%DEST%" mkdir "%DEST%"
copy /Y "%~dp0Start_V3.bat" "%DEST%\Start_V3.bat" >nul
if errorlevel 1 goto :failed
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $desktop=[Environment]::GetFolderPath('DesktopDirectory'); $ws=New-Object -ComObject WScript.Shell; $link=$ws.CreateShortcut((Join-Path $desktop 'FileSearchManager V3.lnk')); $link.TargetPath=(Join-Path $env:DEST 'Start_V3.bat'); $link.WorkingDirectory=$env:DEST; $link.Description='Launch FileSearchManager V3 in Ubuntu WSL'; $link.Save()"
if errorlevel 1 goto :failed
echo Desktop shortcut created: FileSearchManager V3
echo Complete Ubuntu setup first. Double-click the shortcut to start V3.
echo The browser opens when Streamlit is ready (port 8503).
pause
exit /b 0
:failed
echo Shortcut installation failed. Check Windows permissions and try again.
pause
exit /b 1
