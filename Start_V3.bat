@echo off
setlocal
cd /d "%USERPROFILE%"
title FileSearchManager V3 - Server
rem Change Ubuntu only if your WSL distro has a different name.
set "WSL_DISTRO=Ubuntu"
set "APP_PORT=8503"
set "APP_URL=http://localhost:%APP_PORT%"
echo Checking FileSearchManager V3 in Ubuntu...
wsl.exe -d "%WSL_DISTRO%" -- bash -lc "test -f ~/FileSearchManager/V3_RELEASE || test -f ~/FileSearchManager_V3/V3_RELEASE"
if errorlevel 1 (
    echo V3 not found. Extract to ~/FileSearchManager_V3 or integrate into ~/FileSearchManager.
    echo Check the WSL distro name using wsl -l -v.
    pause
    exit /b 1
)
rem Use a dedicated port and wait for Streamlit's health endpoint before opening the browser.
powershell.exe -NoProfile -Command "if (Get-NetTCPConnection -LocalPort %APP_PORT% -State Listen -ErrorAction SilentlyContinue) { exit 1 }; exit 0"
if errorlevel 1 (
    echo Port %APP_PORT% is in use. Stop the previous server or open %APP_URL% if it is already V3.
    pause
    exit /b 1
)
start "V3 browser" /min powershell.exe -NoProfile -Command "$url=$env:APP_URL; for ($i=0; $i -lt 90; $i++) { try { if ((Invoke-WebRequest -UseBasicParsing ($url+'/_stcore/health') -TimeoutSec 2 -ErrorAction Stop).StatusCode -eq 200) { Start-Process $url; exit 0 } } catch {}; Start-Sleep -Seconds 1 }; Write-Host 'Server not ready. Check the V3 terminal.'; Start-Sleep -Seconds 5; exit 1"
echo Starting V3 at %APP_URL% ...
echo Keep this window open. Press Ctrl+C to stop the server.
wsl.exe -d "%WSL_DISTRO%" -- bash -lc "if test -f ~/FileSearchManager/V3_RELEASE; then cd ~/FileSearchManager; else cd ~/FileSearchManager_V3; fi; bash scripts/run_gui.sh %APP_PORT%"
if errorlevel 1 (
    echo Start failed. Run bash scripts/setup.sh in the V3 Ubuntu folder first.
    pause
    exit /b 1
)
