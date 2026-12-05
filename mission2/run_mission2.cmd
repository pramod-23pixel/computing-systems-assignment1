@echo off
cd /d "%~dp0"
echo Mission 2 - observing browser task (about 90 seconds). Please do not use the PC.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0mission2_observe.ps1"
echo DONE > "%~dp0m2_done.flag"
