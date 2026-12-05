# Mission 1 - device profile (no serial numbers, MAC or IP addresses are collected)
$out = Join-Path $PSScriptRoot "mission1_output.txt"
$r = @()
$r += "Collected: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
$r += "`n=== Operating system ==="
$r += (Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, BuildNumber, OSArchitecture | Format-List | Out-String).Trim()
$r += (Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion' | Select-Object DisplayVersion | Format-List | Out-String).Trim()
$r += "`n=== Computer system ==="
$r += (Get-CimInstance Win32_ComputerSystem | Select-Object Manufacturer, Model, SystemType, PCSystemType, @{n='TotalPhysicalMemoryGB';e={[math]::Round($_.TotalPhysicalMemory/1GB,2)}} | Format-List | Out-String).Trim()
$r += (Get-CimInstance Win32_BaseBoard | Select-Object Manufacturer, Product | Format-List | Out-String).Trim()
$r += "`n=== Processor ==="
$r += (Get-CimInstance Win32_Processor | Select-Object Name, Manufacturer, NumberOfCores, NumberOfLogicalProcessors, MaxClockSpeed, L2CacheSize, L3CacheSize, Architecture, VirtualizationFirmwareEnabled | Format-List | Out-String).Trim()
$r += "`n=== Memory modules ==="
$r += (Get-CimInstance Win32_PhysicalMemory | Select-Object BankLabel, @{n='CapacityGB';e={$_.Capacity/1GB}}, Speed, ConfiguredClockSpeed, SMBIOSMemoryType, FormFactor, Manufacturer, PartNumber | Format-Table -AutoSize | Out-String -Width 200).Trim()
$r += "`n=== Physical disks ==="
$r += (Get-PhysicalDisk | Select-Object FriendlyName, MediaType, BusType, @{n='SizeGB';e={[math]::Round($_.Size/1GB,1)}} | Format-Table -AutoSize | Out-String -Width 200).Trim()
$r += "`n=== Volumes ==="
$r += (Get-Volume | Where-Object DriveLetter | Select-Object DriveLetter, FileSystemLabel, FileSystem, DriveType, @{n='SizeGB';e={[math]::Round($_.Size/1GB,1)}}, @{n='FreeGB';e={[math]::Round($_.SizeRemaining/1GB,1)}} | Format-Table -AutoSize | Out-String -Width 200).Trim()
$r += "`n=== Graphics ==="
$r += (Get-CimInstance Win32_VideoController | Select-Object Name, DriverVersion, CurrentHorizontalResolution, CurrentVerticalResolution, CurrentRefreshRate | Format-List | Out-String).Trim()
$r += "`n=== Network adapters (no MAC/IP collected) ==="
$r += (Get-NetAdapter | Select-Object Name, InterfaceDescription, Status, LinkSpeed, MediaType | Format-Table -AutoSize | Out-String -Width 220).Trim()
$r += "`n=== Python ==="
$py = $null
foreach ($c in @("$env:USERPROFILE\miniconda3\python.exe","$env:USERPROFILE\anaconda3\python.exe")) { if (Test-Path $c) { $py = $c; break } }
if (-not $py) { $cmd = Get-Command python -ErrorAction SilentlyContinue; if ($cmd) { $py = $cmd.Source } }
if ($py) { $r += "Interpreter: $py"; $r += (& $py -c "import sys,platform;print(sys.version);print(platform.platform())") }
else { $r += "Python not found" }
$r | Out-File -FilePath $out -Encoding utf8
"Done: $out"
