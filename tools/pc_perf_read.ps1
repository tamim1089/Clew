# pc_perf_read.ps1  READ ONLY. Prints every value that docs/pc-performance-checklist.md refers to.
# It changes nothing, starts no GPU work, installs nothing and stops nothing.
# Run it on a lab PC by piping it in (from the laptop, over ssh):
#   ssh <user>@<ip> "powershell -NoProfile -ExecutionPolicy Bypass -Command -" < tools/pc_perf_read.ps1
# Output is one "key = value" line per fact under "== section" headers, so two runs can be compared with diff.
# Needs Windows PowerShell 5.1. It takes about 20 seconds.
$ErrorActionPreference = 'SilentlyContinue'
$ProgressPreference = 'SilentlyContinue'
$env:WSL_UTF8 = '1'

function Row($k, $v) { '{0,-30} = {1}' -f $k, $v }
function Sec($t) { ''; "== $t" }
function Acv($sub, $name) {
  $r = powercfg /qh SCHEME_CURRENT $sub $name | Select-String 'Current AC Power Setting Index'
  if ($r) { [Convert]::ToInt32(($r.Line -split ':')[-1].Trim().Substring(2), 16) } else { 'n/a' }
}
function Reg($path, $name) { $i = Get-ItemProperty -Path $path -Name $name; if ($i) { $i.$name } else { '(not set)' } }
function Ctr($path) { $c = Get-Counter $path -SampleInterval 1 -MaxSamples 1; if ($c) { [math]::Round($c.CounterSamples[0].CookedValue, 1) } else { 'n/a' } }

Sec 'host'
Row 'computer' $env:COMPUTERNAME
$os = Get-CimInstance Win32_OperatingSystem
Row 'windows' ("{0} build {1}.{2}" -f $os.Caption, $os.BuildNumber, (Reg 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion' 'UBR'))
Row 'read at' (Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
Row 'uptime hours' ('{0:n1}' -f ((Get-Date) - $os.LastBootUpTime).TotalHours)
$cs = Get-CimInstance Win32_ComputerSystem
Row 'board' ((Get-CimInstance Win32_BaseBoard | ForEach-Object { $_.Manufacturer + ' ' + $_.Product }) -join '')
Row 'bios' ((Get-CimInstance Win32_BIOS | ForEach-Object { $_.SMBIOSBIOSVersion + ' ' + $_.ReleaseDate.ToString('yyyy-MM-dd') }) -join '')
Row 'hypervisor present' $cs.HypervisorPresent

Sec 'cpu'
$c = Get-CimInstance Win32_Processor | Select-Object -First 1
Row 'cpu' $c.Name.Trim()
Row 'cores / logical' ("{0} / {1}" -f $c.NumberOfCores, $c.NumberOfLogicalProcessors)
Row 'cpu load now percent' $c.LoadPercentage
Row 'cpu frequency now MHz' (Ctr '\Processor Information(_Total)\Processor Frequency')
Row 'cpu performance percent' (Ctr '\Processor Information(_Total)\% Processor Performance')
Row 'cpu utility percent' (Ctr '\Processor Information(_Total)\% Processor Utility')

Sec 'power plan (AC values)'
Row 'active plan' ((powercfg /getactivescheme) -replace '^Power Scheme GUID:\s*', '')
Row 'min processor state percent' (Acv 'SUB_PROCESSOR' 'PROCTHROTTLEMIN')
Row 'max processor state percent' (Acv 'SUB_PROCESSOR' 'PROCTHROTTLEMAX')
Row 'boost mode (2 = aggressive)' (Acv 'SUB_PROCESSOR' 'PERFBOOSTMODE')
Row 'energy preference (0 = speed)' (Acv 'SUB_PROCESSOR' 'PERFEPP')
Row 'core parking min cores percent' (Acv 'SUB_PROCESSOR' 'CPMINCORES')
Row 'pcie link power saving (0 = off)' (Acv 'SUB_PCIEXPRESS' 'ASPM')
Row 'sleep after seconds (0 = never)' (Acv 'SUB_SLEEP' 'STANDBYIDLE')
Row 'hibernate after secs (0 = never)' (Acv 'SUB_SLEEP' 'HIBERNATEIDLE')
Row 'disk off after secs (0 = never)' (Acv 'SUB_DISK' 'DISKIDLE')
Row 'wifi card power (0 = full)' (Acv '19cbb8fa-5279-450e-9fac-8a3d5fedd0c1' '12bbebe6-58d6-4636-95bb-3217ef867c1a')
Row 'power throttling off (policy)' (Reg 'HKLM:\SYSTEM\CurrentControlSet\Control\Power\PowerThrottling' 'PowerThrottlingOff')
Row 'user presence QoS off' (Reg 'HKLM:\SYSTEM\CurrentControlSet\Control\Power\PowerThrottling' 'DisableUserPresenceQos')

Sec 'memory'
Row 'ram total GB' ('{0:n1}' -f ($os.TotalVisibleMemorySize / 1MB))
Row 'ram free GB' ('{0:n1}' -f ($os.FreePhysicalMemory / 1MB))
$dimms = Get-CimInstance Win32_PhysicalMemory
Row 'dimm count' @($dimms).Count
foreach ($d in $dimms) { Row ('dimm ' + $d.DeviceLocator) ("{0} GB, rated {1} MT/s, running {2} MT/s, {3}" -f [int]($d.Capacity / 1GB), $d.Speed, $d.ConfiguredClockSpeed, $d.PartNumber.Trim()) }
Row 'pagefile' ((Get-CimInstance Win32_PageFileUsage | ForEach-Object { "{0} size {1} MB used {2} MB" -f $_.Name, $_.AllocatedBaseSize, $_.CurrentUsage }) -join '; ')

Sec 'gpu (nvidia-smi)'
$q = 'name,driver_version,pstate,utilization.gpu,power.draw,power.limit,power.default_limit,power.max_limit,clocks.sm,clocks.max.sm,clocks.mem,memory.used,memory.total,temperature.gpu,display_active,driver_model.current,pcie.link.gen.current,pcie.link.gen.max,pcie.link.width.current,pcie.link.width.max,clocks_event_reasons.active'
$names = $q -split ','
$v = (nvidia-smi "--query-gpu=$q" '--format=csv,noheader,nounits') -split ',\s*'
for ($i = 0; $i -lt $names.Count; $i++) { Row $names[$i] $v[$i] }
$ap = nvidia-smi '--query-compute-apps=pid,process_name,used_memory' '--format=csv,noheader'
Row 'compute apps listed by driver' @($ap | Where-Object { $_ -match 'python|walk|sionna|mitsuba' }).Count
$perf = nvidia-smi -q -d PERFORMANCE
foreach ($key in 'SW Power Cap  ', 'HW Slowdown  ', 'HW Thermal Slowdown  ', 'Reliability  ', 'SW Power Capping  ') { $m = $perf | Select-String -SimpleMatch $key | Select-Object -First 1; if ($m) { Row ('event ' + $key.Trim()) (($m.Line -split ':')[-1].Trim()) } }
$gm = Get-Counter '\GPU Adapter Memory(*)\Dedicated Usage', '\GPU Adapter Memory(*)\Shared Usage' -MaxSamples 1
if ($gm) { foreach ($s in $gm.CounterSamples) { if ($s.CookedValue -gt 0) { Row ('windows gpu mem adapter ' + ($s.InstanceName -replace '^.*_phys_', '') + ' ' + ($s.Path -replace '^.*\\', '') + ' MB') ([int]($s.CookedValue / 1MB)) } } }
Row 'HwSchMode (2 = on, 1 = off)' (Reg 'HKLM:\SYSTEM\CurrentControlSet\Control\GraphicsDrivers' 'HwSchMode')
Row 'TdrDelay seconds (default 2)' (Reg 'HKLM:\SYSTEM\CurrentControlSet\Control\GraphicsDrivers' 'TdrDelay')
Row 'TdrLevel (3 = default)' (Reg 'HKLM:\SYSTEM\CurrentControlSet\Control\GraphicsDrivers' 'TdrLevel')
Row 'display adapters' ((Get-CimInstance Win32_VideoController | ForEach-Object { $_.Name + ' [' + $_.CurrentHorizontalResolution + 'x' + $_.CurrentVerticalResolution + ']' }) -join ' | ')
Row 'gpu resets (tdr) 14 days' @(Get-WinEvent -FilterHashtable @{ LogName = 'System'; ProviderName = 'Display'; Id = 4101; StartTime = (Get-Date).AddDays(-14) }).Count

Sec 'security features'
$dg = Get-CimInstance -ClassName Win32_DeviceGuard -Namespace root\Microsoft\Windows\DeviceGuard
Row 'vbs status (2 = running)' $dg.VirtualizationBasedSecurityStatus
Row 'security services running' ($dg.SecurityServicesRunning -join ',')
Row 'memory integrity (hvci) setting' (Reg 'HKLM:\SYSTEM\CurrentControlSet\Control\DeviceGuard\Scenarios\HypervisorEnforcedCodeIntegrity' 'Enabled')
$mp = Get-MpPreference
$ms = Get-MpComputerStatus
Row 'defender real-time on' $ms.RealTimeProtectionEnabled
Row 'defender tamper protected' $ms.IsTamperProtected
Row 'defender performance mode' $mp.PerformanceModeStatus
Row 'defender scan cpu cap percent' $mp.ScanAvgCPULoadFactor
Row 'defender scan only when idle' $mp.ScanOnlyIfIdleEnabled
Row 'defender quick scan last' $ms.QuickScanEndTime
Row 'defender full scan last' $ms.FullScanEndTime
Row 'defender exclusion count' @($mp.ExclusionPath).Count
foreach ($e in $mp.ExclusionPath) { Row '  exclusion path' ($e + '   exists on disk: ' + (Test-Path -LiteralPath $e)) }
foreach ($e in $mp.ExclusionProcess) { Row '  exclusion process' $e }
foreach ($e in $mp.ExclusionExtension) { Row '  exclusion extension' $e }
Row 'miner process running' (@(Get-Process | Where-Object { $_.Name -match 'SRB|miner|xmrig' }).Count -gt 0)

Sec 'background load'
Row 'top cpu time since boot' ''
Get-Process | Sort-Object CPU -Descending | Select-Object -First 8 | ForEach-Object { Row ('  ' + $_.Name) ('{0} s, priority {1}' -f [int]$_.CPU, $_.PriorityClass) }
foreach ($n in 'AsusFanControlService', 'LightingService', 'WSearch', 'SysMain', 'MsMpEng') { $p = Get-Process -Name $n; if ($p) { Row ('cpu s ' + $n) ('{0:n0}' -f ($p | Measure-Object CPU -Sum).Sum) } }
foreach ($n in 'WSearch', 'SysMain', 'wuauserv', 'sshd', 'Tailscale') { $s = Get-Service -Name $n; if ($s) { Row ('service ' + $n) ($s.Status.ToString() + ', ' + $s.StartType) } }
Row 'startup items' @(Get-CimInstance Win32_StartupCommand).Count

Sec 'disk'
$sys = Get-Volume -DriveLetter C
Row 'c: free GB of size GB' ('{0:n0} of {1:n0}' -f ($sys.SizeRemaining / 1GB), ($sys.Size / 1GB))
Row 'physical disks' ((Get-PhysicalDisk | ForEach-Object { '{0} {1} {2} {3:n0} GB health {4}' -f $_.FriendlyName, $_.MediaType, $_.BusType, ($_.Size / 1GB), $_.HealthStatus }) -join ' | ')
foreach ($f in Get-ChildItem "$env:LOCALAPPDATA\Packages" -Recurse -Filter ext4.vhdx -Depth 3) { Row 'wsl disk file GB' ('{0:n1}' -f ($f.Length / 1GB)) }
Row 'defender excludes the wsl disk' ((@($mp.ExclusionPath) | Where-Object { $_ -match 'Packages|wsl|vhdx' }).Count -gt 0)

Sec 'updates and restarts'
Row 'reboot pending (update)' (Test-Path 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\RebootRequired')
Row 'reboot pending (servicing)' (Test-Path 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Component Based Servicing\RebootPending')
Row 'active hours' ((Reg 'HKLM:\SOFTWARE\Microsoft\WindowsUpdate\UX\Settings' 'ActiveHoursStart').ToString() + ' to ' + (Reg 'HKLM:\SOFTWARE\Microsoft\WindowsUpdate\UX\Settings' 'ActiveHoursEnd').ToString())
Row 'policy NoAutoRebootWithLoggedOnUsers' (Reg 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU' 'NoAutoRebootWithLoggedOnUsers')
Row 'updates paused until' (Reg 'HKLM:\SOFTWARE\Microsoft\WindowsUpdate\UX\Settings' 'PauseUpdatesExpiryTime')
Row 'restart events 30 days' @(Get-WinEvent -FilterHashtable @{ LogName = 'System'; Id = 1074; StartTime = (Get-Date).AddDays(-30) }).Count
Get-WinEvent -FilterHashtable @{ LogName = 'System'; Id = 1074; StartTime = (Get-Date).AddDays(-30) } -MaxEvents 4 | ForEach-Object { Row ('  ' + $_.TimeCreated.ToString('yyyy-MM-dd HH:mm')) ('by ' + $_.Properties[0].Value + ', ' + $_.Properties[4].Value + ', ' + $_.Properties[2].Value) }
Row 'crash reboots 30 days (id 41)' @(Get-WinEvent -FilterHashtable @{ LogName = 'System'; ProviderName = 'Microsoft-Windows-Kernel-Power'; Id = 41; StartTime = (Get-Date).AddDays(-30) }).Count

Sec 'network'
Get-NetAdapter -Physical | ForEach-Object { Row ('adapter ' + $_.Name) ('{0}, {1}, {2}' -f $_.Status, $_.LinkSpeed, $_.PhysicalMediaType) }
$w = netsh wlan show interfaces
foreach ($key in 'Radio type', 'Band', 'Channel', 'Receive rate', 'Transmit rate', 'Signal') { $m = $w | Select-String ('^\s+' + $key + '\s+:') | Select-Object -First 1; if ($m) { Row ('wifi ' + $key.ToLower()) (($m.Line -split ':', 2)[1].Trim()) } }
Get-NetAdapter -Physical | Where-Object { $_.PhysicalMediaType -match '802.11|Native' } | ForEach-Object { $pm = Get-NetAdapterPowerManagement -Name $_.Name; if ($pm) { Row ('wifi may sleep: ' + $_.Name) $pm.AllowComputerToTurnOffDevice } }

Sec 'wsl'
$wv = wsl --version
Row 'wsl version' (($wv | Select-Object -First 1) -replace "`0", '')
$cfg = Join-Path $env:USERPROFILE '.wslconfig'
Row '.wslconfig exists' (Test-Path $cfg)
if (Test-Path $cfg) { Get-Content $cfg | ForEach-Object { Row '  .wslconfig line' $_ } }
$list = (wsl -l -v) -replace "`0", ''
foreach ($l in $list) { Row '  wsl list' ($l.Trim()) }
Row 'vm processes' ((Get-Process | Where-Object { $_.Name -match '^(vmmem|vmwp|wslservice)' } | ForEach-Object { '{0} cpu {1} s prio {2}' -f $_.Name, [int]$_.CPU, $_.PriorityClass }) -join '; ')
Row 'done at' (Get-Date -Format 'HH:mm:ss')
