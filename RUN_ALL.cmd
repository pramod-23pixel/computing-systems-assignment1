@echo off
cd /d "%~dp0"
echo [1/3] Mission 1 - collecting device profile...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0mission1\mission1_profile.ps1"
echo [2/3] Mission 2 - observing browser task (about 90 seconds, please do not use the PC)...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0mission2\mission2_observe.ps1"
echo [3/3] Mission 3 - running threads benchmark (a few minutes)...
call "%~dp0mission3\run_benchmark.cmd"
echo ALL DONE > "%~dp0done.flag"
echo All done. You can close this window.
