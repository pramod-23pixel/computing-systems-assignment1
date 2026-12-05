@echo off
cd /d "%~dp0"
set PY=%USERPROFILE%\miniconda3\python.exe
if not exist "%PY%" set PY=python
echo --- power state --- > followup_output.txt
powercfg /getactivescheme >> followup_output.txt
powershell -NoProfile -Command "Get-CimInstance Win32_Battery | Select-Object BatteryStatus,EstimatedChargeRemaining | Format-List" >> followup_output.txt
powershell -NoProfile -Command "Get-CimInstance Win32_Processor | Select-Object Name,CurrentClockSpeed,MaxClockSpeed,LoadPercentage | Format-List" >> followup_output.txt
echo --- interleaved run --- >> followup_output.txt
"%PY%" -u followup_interleaved.py >> followup_output.txt 2>&1
echo --- affinity runs (cpu_label,seconds,result) --- > affinity_output.txt
for /L %%i in (1,1,5) do (
  start "" /wait /b /affinity 0x1 "%PY%" affinity_probe.py cpu0 >> affinity_output.txt
  start "" /wait /b /affinity 0x80 "%PY%" affinity_probe.py cpu7 >> affinity_output.txt
)
echo DONE > followup_done.flag
