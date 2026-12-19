@echo off
rem Starts qb_bridge.py by itself at every logon on Windows (no window). Run once, from the folder that holds qb_bridge.py:
rem   install-windows.bat           (install or update)
rem   install-windows.bat remove    (stop and remove)
rem It also tells Ollama to solve OLLAMA_NUM_PARALLEL questions at once (1 by default: more fills the memory of a 16 GB computer).
setlocal
set DIR=%~dp0
set PAR=1
if /I "%1"=="remove" (
  schtasks /delete /tn "Kegeyli AI bridge" /f
  taskkill /f /fi "WINDOWTITLE eq qb_bridge*" >nul 2>&1
  echo Removed. The bridge no longer starts by itself.
  exit /b 0
)
findstr /c:"\"token\"" "%DIR%bridge_config.json" >nul 2>&1 || (
  echo First run:  python qb_bridge.py --setup CODE   ^(code from the portal^)
  exit /b 1
)
for /f "delims=" %%p in ('where pythonw 2^>nul') do if not defined PYW set PYW=%%p
if not defined PYW ( echo Python 3 is not installed: get it from python.org and tick "Add python.exe to PATH". & exit /b 1 )
setx OLLAMA_NUM_PARALLEL %PAR% >nul
schtasks /create /f /tn "Kegeyli AI bridge" /sc onlogon /rl limited /tr "\"%PYW%\" \"%DIR%qb_bridge.py\"" >nul
schtasks /run /tn "Kegeyli AI bridge" >nul
echo Installed. The bridge runs now and after every logon. Log: %DIR%bridge.log
echo Quit Ollama (tray icon) and open it again once, so it solves %PAR% questions at once.
echo To keep it working at night: Settings, System, Power: Sleep = Never (when plugged in).
