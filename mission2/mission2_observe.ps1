# Mission 2 - observe the PC while a browser opens 5 tabs.
# Edge is started InPrivate with its own temporary profile folder, so it never signs in or syncs and the
# user's normal browser is untouched. Screenshots capture ONLY the test Edge window, never the whole screen.
$dir = $PSScriptRoot
$csv = Join-Path $dir "mission2_samples.csv"
$log = Join-Path $dir "mission2_log.txt"
$prof = Join-Path $env:TEMP "cs_assign_edge_test"
$old  = Join-Path $env:TEMP "cs_assign_edge_profile"   # profile left by the first attempt - removed
foreach ($p in @($prof,$old)) { if (Test-Path $p) { Remove-Item $p -Recurse -Force -ErrorAction SilentlyContinue } }
$edge = @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe","$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
$urls = @("https://en.wikipedia.org/wiki/Central_processing_unit","https://www.python.org","https://github.com","https://www.bits-pilani.ac.in","https://www.youtube.com")
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices;
public class W {
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int n);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint f);
  public struct RECT { public int L, T, R, B; }
}
"@
[void][W]::SetProcessDPIAware()
function EdgeProcs { Get-CimInstance Win32_Process -Filter "Name='msedge.exe'" | Where-Object { $_.CommandLine -like "*cs_assign_edge_test*" } }
function EdgeWindow {
  foreach ($m in (EdgeProcs | Where-Object { $_.CommandLine -notlike '*--type=*' })) {
    $gp = Get-Process -Id $m.ProcessId -ErrorAction SilentlyContinue
    if ($gp -and $gp.MainWindowHandle -ne [IntPtr]::Zero) { return $gp.MainWindowHandle } }
  return [IntPtr]::Zero
}
function ShotEdge($name) {
  $h = EdgeWindow; if ($h -eq [IntPtr]::Zero) { "No Edge window for $name" | Out-File $log -Append; return }
  $r = New-Object W+RECT; [void][W]::GetWindowRect($h, [ref]$r)
  $w = $r.R - $r.L; $ht = $r.B - $r.T
  $bmp = New-Object System.Drawing.Bitmap $w, $ht
  $g = [System.Drawing.Graphics]::FromImage($bmp); $hdc = $g.GetHdc()
  [void][W]::PrintWindow($h, $hdc, 2)      # renders only this window, even if others overlap it
  $g.ReleaseHdc($hdc); $g.Dispose()
  $bmp.Save((Join-Path $dir "$name.png"), [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
}
$counters = @('\Processor(_Total)\% Processor Time','\Memory\Available MBytes','\Memory\% Committed Bytes In Use','\Memory\Committed Bytes','\Memory\Commit Limit','\PhysicalDisk(_Total)\Disk Bytes/sec','\Network Interface(*)\Bytes Total/sec','\System\Processes','\System\Threads')
$t0 = Get-Date
$rows = New-Object System.Collections.Generic.List[object]
function C($s,$k) { ($s | Where-Object { $_.Path -like "*$k" }).CookedValue }
function Sample($phase, $n) {
  for ($i=0; $i -lt $n; $i++) {
    $s = (Get-Counter -Counter $counters -SampleInterval 1 -MaxSamples 1).CounterSamples
    $net = ($s | Where-Object { $_.Path -like '*network interface*' } | Measure-Object CookedValue -Sum).Sum
    $ep = @(EdgeProcs); $ws = 0; $th = 0
    foreach ($p in $ep) { $ws += $p.WorkingSetSize; $th += $p.ThreadCount }
    $rows.Add([pscustomobject]@{
      t_s = [math]::Round(((Get-Date)-$t0).TotalSeconds,1); phase = $phase
      cpu_pct = [math]::Round((C $s '\% processor time'),1)
      avail_mem_MB = [math]::Round((C $s '\available mbytes'),0)
      commit_pct = [math]::Round((C $s '\% committed bytes in use'),1)
      committed_GB = [math]::Round((C $s '\committed bytes')/1GB,2)
      commit_limit_GB = [math]::Round((C $s '\commit limit')/1GB,2)
      disk_MBps = [math]::Round((C $s '\disk bytes/sec')/1MB,2)
      net_KBps = [math]::Round($net/1KB,1)
      sys_processes = [int](C $s '\system\processes'); sys_threads = [int](C $s '\system\threads')
      edge_procs = $ep.Count; edge_threads = $th; edge_ws_MB = [math]::Round($ws/1MB,1)
    })
  }
}
"Mission 2 run started $t0" | Out-File $log -Encoding utf8
Sample 'before' 15
"Launching Edge (InPrivate, temporary profile) with $($urls.Count) tabs at $(Get-Date -Format HH:mm:ss)" | Out-File $log -Append
$eargs = @("--user-data-dir=$prof","--inprivate","--no-first-run","--no-default-browser-check","--start-maximized") + $urls
Start-Process -FilePath $edge -ArgumentList $eargs
Sample 'during' 10; ShotEdge 'm2_during_edge_window'
Sample 'during' 15
Sample 'after' 10; ShotEdge 'm2_after_edge_window'
Sample 'after' 10
"Closing Edge at $(Get-Date -Format HH:mm:ss)" | Out-File $log -Append
$h = EdgeWindow
foreach ($m in (EdgeProcs | Where-Object { $_.CommandLine -notlike '*--type=*' })) { $gp = Get-Process -Id $m.ProcessId -ErrorAction SilentlyContinue; if ($gp) { [void]$gp.CloseMainWindow() } }
Sample 'closing' 5
EdgeProcs | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Sample 'closing' 10
$rows | Export-Csv -Path $csv -NoTypeInformation -Encoding utf8
Start-Sleep 2; if (Test-Path $prof) { Remove-Item $prof -Recurse -Force -ErrorAction SilentlyContinue }
"Temporary profile removed: $(-not (Test-Path $prof)); old profile removed: $(-not (Test-Path $old))" | Out-File $log -Append
"Done $(Get-Date)" | Out-File $log -Append
