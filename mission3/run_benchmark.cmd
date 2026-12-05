@echo off
cd /d "%~dp0"
set PY=%USERPROFILE%\miniconda3\python.exe
if not exist "%PY%" set PY=python
"%PY%" threads_benchmark.py > benchmark_output.txt 2>&1
type benchmark_output.txt
