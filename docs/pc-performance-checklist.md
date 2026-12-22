# Lab PC performance checklist (two RTX 5060 PCs)

Written 2026-12-16. Values marked "measured" were read from the PCs today with `tools/pc_perf_read.ps1` and `nvidia-smi`. Nothing on the PCs was changed.

## Summary: the five things that matter most

1. PC 2 does no work. GPU 0% busy, no WSL installed, no Python (measured). Getting it to run scans about doubles total throughput (estimate: it is an identical machine). A person or the lead must install WSL and the driver there.
2. Scans die when the link drops. PC 1 is on Wi-Fi at 10% signal and both Ethernet ports are unplugged (measured). Plug in a cable on both. This protects runs, it does not make a window faster.
3. Nothing is saved until the end of a walk. `run()` in `sim/walk.py` keeps every window in memory and writes one file at the very end (read in code). PC 1 had 29 restart or power-off events and 1 crash reboot in 30 days (measured). Save one small file per window so a restart loses minutes, not the whole walk.
4. Window width is the biggest speed lever and it is already DONE: 0.2 m windows ran the same stretch in 1.3 s instead of 3.9 s (3.0 times, measured by the lead) and cut GPU memory from 7.85 to 2.8 GB. Next test: sweep the width (0.1, 0.2, 0.4 m) and test two scans at once on one GPU.
5. The GPU is not the limit in power terms. During two scans it ran at 25 to 57 W of 155 W, with 4.7 to 5.1 GB used (measured today, 25 s sample). Raising limits, clocks or the power plan cannot help. Only more parallel work, or less waiting, can.

Everything else is small or unmeasured. Section "LEAVE ALONE" lists the popular tweaks that do nothing here, with the number that shows it.

## How to read this file

Marks: DONE, TEST FIRST, NEEDS A PERSON, OWNER DECIDES, LEAVE ALONE. Gain status: measured, source (a page says so), estimate (my guess, not a number from the PC). Items are sorted by expected gain per minute of effort, best first.

Re-read every value in this file with:

```bash
ssh <user>@<ip> "powershell -NoProfile -ExecutionPolicy Bypass -Command -" < tools/pc_perf_read.ps1
```

PC 1 is the one with WSL and a scan running. PC 2 is idle. Keep the output of each run and compare with `diff`.

## Values now (measured 2026-12-16, about 20:01 laptop clock)

| Value | PC 1 | PC 2 |
|---|---|---|
| Board, BIOS | ASUS TUF B650M-PLUS WIFI, 3854 (2026-04-03) | same |
| CPU | Ryzen 7 7800X3D, 8 cores, 16 threads | same |
| CPU speed now | 113% of nominal under load (boosting) | 106% idle |
| Power plan | High performance, max 100%, boost 2, EPP 0, parking min 100% | same |
| Min processor state | 0% | 0% |
| RAM | 2 x 16 GB, running 6000 MT/s | 2 x 16 GB, running 4800 MT/s, part number says 6000 |
| Pagefile | 11264 MB, 156 MB used | 2048 MB, 139 MB used |
| GPU, driver | RTX 5060, 621.40 | RTX 5060, 616.56 |
| GPU state | P1, 2887 of 3090 MHz, 56 W of 155 W | P8 idle, 8.9 W |
| GPU memory used | 5144 of 8151 MiB (two scans) | 730 MiB (desktop only) |
| PCIe link | gen 4 x8 (max gen 4 x8) | gen 1 x8 idle (max gen 4 x8) |
| Clock limit reasons | none active except "Reliability" | same |
| Display on the GPU | yes, 1920x1080 | yes, 1920x1080 |
| GPU scheduling (HwSchMode) | 1 (off) | not set |
| TDR keys | not set (default 2 s); 0 GPU resets in 14 days | same |
| Memory integrity / VBS | on, running | on, running |
| Defender | real-time on, tamper protected, scan CPU cap 50%, scans only when idle | same |
| Defender exclusions | 2 paths for SRBMiner, both folders missing | 1 path (Call of Duty HQ), folder missing |
| WSL | 2.7.11.0, Ubuntu running, no `.wslconfig`, VM sees 16 CPUs and 15.9 GB | not installed |
| Network | Wi-Fi 5 GHz 802.11ac, signal 10%, 325 Mbps; Ethernet unplugged | Wi-Fi 2.4 GHz 802.11n, signal 45%, 86.7 Mbps; Ethernet unplugged |
| Wi-Fi card may sleep | yes | yes |
| Updates | no pending reboot, active hours 10 to 23, no policy | no pending reboot, active hours 7 to 22, no policy |
| Restart events, 30 days | 29, plus 1 crash reboot | 35, no crash reboot |
| Startup items | 28 | 20 |
| ASUS services CPU since boot | Lighting 390 s, fan 378 s | Lighting 387 s, fan 386 s |
| Defender CPU since boot (1.3 h) | 219 s | 241 s |

Two things the lead's numbers add: the old scan showed 100% busy at only 37 to 50 W and used 7.85 of 8.15 GB; after the 0.2 m change it showed 90% busy, 74 W and 2.8 GB. One scan window profile: 10.3 of 13.3 s inside `shrink()` in sionna `paths_buffer.py`, where Python waits for the GPU.

## Page reading log

Status words: full = whole page fetched as text; partly = search excerpts only; extract = fetch tool returned a short answer to a question, not the whole page; blocked = could not open (logged in `LINKS_FOR_YOU.md`); unread.

| Page | What I used it for | Status |
|---|---|---|
| Microsoft Learn, WSL advanced settings (`/windows/wsl/wsl-config`) | `.wslconfig` keys, idle timeouts, memory and CPU defaults | full |
| Microsoft Learn, WSL file systems (`/windows/wsl/filesystems`) | keep Linux files in the Linux disk | full |
| Microsoft Learn, CUDA on WSL (`/windows/ai/directml/gpu-cuda-in-wsl`) | WSL kernel needs 5.10.43.3 or newer | full |
| Microsoft Learn, TDR registry keys (`/windows-hardware/drivers/display/tdr-registry-keys`) | TdrDelay default 2 s, "end users should not change" | full |
| Microsoft Learn, Quality of Service (`/windows/win32/procthread/quality-of-service`) | which processes Windows slows down and when | full |
| Microsoft Learn, Defender exclusions (`/defender-endpoint/configure-exclusions-microsoft-defender-antivirus`) | add, list, remove exclusions | full |
| Microsoft Learn, memory integrity (`/windows/security/hardware-security/enable-virtualization-based-protection-of-code-integrity`) | what it does, Zen 2 and newer lower cost | full |
| Microsoft Learn, PERFBOOSTMODE and power tuning | boost mode 2 means aggressive; EPP 0 favours speed | partly |
| Microsoft Learn, Windows Update restarts (`/windows/deployment/update/waas-restart`, `update-policies`) | active hours, no-auto-restart policy caveats | partly |
| Microsoft Learn, Dev Drive and Defender performance mode | applies to a Dev Drive only, not C: or the Linux disk | partly |
| Microsoft DirectX blog, hardware-accelerated GPU scheduling | "no significant change expected", off by default | extract |
| NVIDIA CUDA on WSL user guide (`docs.nvidia.com/cuda/wsl-user-guide`) | limits: managed memory slow, pinned memory limited, no persistence mode; MPS not mentioned | extract |
| NVIDIA nvidia-smi documentation (`docs.nvidia.com/deploy/nvidia-smi`) | meaning of utilization.gpu, power limit, clock locks | extract, first 100000 of 192209 characters only |
| NVIDIA CUDA environment variables page | CUDA cache default 1 GiB, lazy module loading | extract |
| NVIDIA CUDA driver API, context flags | host thread spins while waiting for the GPU by default | extract |
| Dr.Jit docs, `eval.html` | lazy evaluation, `~/.drjit` cache, OptiX cache file | extract |
| Dr.Jit source docstrings (`src/python/docstr.rst`, 413 KB) | `flush_malloc_cache`, `flush_kernel_cache`, `sync_thread`, `set_thread_count`, `kernel_history`, JitFlag | read only those sections in full; the rest unread |
| Dr.Jit docs `bench.rst`, `debug.rst` | grep for cache and sync terms only | partly |
| Sionna RT docs, PathSolver page | parameters; fixed seed is not deterministic | extract |
| Sionna RT docs, scene page | `merge_shapes` default True | extract |
| ASUS TUF GAMING B650M-PLUS WIFI tech spec | x16 slot is PCIe 4.0; supports EXPO | extract |
| Press articles on DDR5-6000 for Ryzen 7000 | background only, not primary | search snippets |
| NVIDIA support article 5490, CUDA sysmem fallback | spill to system RAM when VRAM is full | blocked (403) |
| AMD EXPO page; AMD 7800X3D spec page | EXPO and memory limits | blocked (timeout) |
| NVIDIA MPS docs, OptiX docs, NVIDIA driver release notes, WSL release notes, AMD chipset and V-Cache driver docs, Sionna performance guidance beyond the PathSolver page | | unread (stopped by time) |

## The checklist, best gain per minute first

### 1. Put PC 2 to work (OWNER DECIDES, then the lead)

- Change: install WSL with Ubuntu on PC 2, the same NVIDIA driver as PC 1, and the Clew environment. Then run scans there.
- Now: PC 1 has WSL 2.7.11.0 and driver 621.40. PC 2 has no WSL (the script prints `wsl installed = False`), driver 616.56, GPU 0% busy (all measured).
- Why: the second machine is idle. Same CPU, same GPU, same board.
- Gain: up to 2 times total scans per hour (estimate, from identical hardware). A scan took 16 s on the PC against 291 s on the laptop (project note), so PC 2 matters more than any setting below.
- Test: run the benchmark plan on both PCs and compare window times and results.
- Undo: `wsl --unregister Ubuntu`, uninstall the driver.
- Risk: a driver install and WSL feature install normally need a restart. An earlier install on PC 2 was refused by the permission check, so this needs the lead or a person with admin rights. Update the driver on PC 2 to the same version as PC 1 before comparing results (item 14).
- Who: lead (remote) or a person.
- Mark: OWNER DECIDES.

### 2. Plug in Ethernet on both PCs (NEEDS A PERSON)

- Change: connect a network cable on both PCs. Windows prefers the wired link.
- Now: both Ethernet ports are `Disconnected`. PC 1 Wi-Fi signal 10% at 325 Mbps; PC 2 signal 45% on 2.4 GHz 802.11n at 86.7 Mbps. Both Wi-Fi cards are allowed to sleep (all measured).
- Why: a scan only lives while an SSH session is attached (project note: WSL stops when no session is attached). A 10% Wi-Fi signal drops sessions. The gain is fewer lost runs. It does not change window time.
- Gain: fewer lost runs (estimate, no drop count measured). Also faster copying of result files.
- Test: after plugging in, `pc_perf_read.ps1` shows `adapter Ethernet = Up`. Then run `ping -t` from the laptop for 10 minutes and count lost replies, before and after.
- Undo: unplug.
- Risk: none.
- Who: a person (a cable). The lead's `tools/pc_keepalive.ps1` already switches off network power saving when installed; whether it is installed on these PCs was not checked.
- Mark: NEEDS A PERSON.

### 3. Save one file per window so a restart can resume (code, lead)

- Change: in `run()` of `sim/walk.py`, write each window's result to a small file as soon as it is done, and skip windows whose file exists on the next start. Write to a temporary name and rename, so the next start cannot pick up a half-written file.
- Now: `run()` appends to `pairs_H` in memory and calls `np.savez` once after the loop (read in code, lines 329 to 347).
- Why: PC 1 had 29 restart or power-off events and 1 crash reboot in 30 days; one unplanned power-off at 17:59 today (measured). Any restart, update, power cut or WSL stop loses the whole walk.
- Gain: a restart costs one window instead of the whole walk (source: code). Cost of saving: small, one small file per window.
- Test: start a walk, stop it with Ctrl-C at window 5, start again, check that it resumes at window 5 and that the final file equals a straight run (benchmark plan, equality step).
- Undo: delete the partial folder.
- Risk: partial files from an older setting (window width, rays, seed) must not be reused. Put width, rays, depth, seed and `spec_table` in the file name or header.
- Who: lead.
- Mark: TEST FIRST.

### 4. Window width and transmitters per trace (TEST FIRST)

- Change: sweep `WINDOW` (env var in `sim/walk.py`) over 0.1, 0.2, 0.4 m and check time per metre of walk, not per window.
- Now: `WINDOW` default 0.2 (DONE). 0.2 m took 1.3 s against 3.9 s for 2.0 m on the same stretch (measured by the lead). GPU memory 2.8 GB against 7.85 GB.
- Why: the trace cost is not proportional to window width. Wide windows hold many transmitter and receiver pairs and fill the 8 GB card; the old run sat at 7.85 of 8.15 GB.
- Gain: DONE part measured 3.0 times. The sweep may find a better width (unknown).
- Test: run the benchmark plan for each width, three repeats. Compare seconds per metre and GPU memory (`memory.used`). Check that results are equal after cutting the walk into different windows: `windows()` pairs receivers within `PANEL_W` of each transmitter, so every pair must still appear exactly once.
- Undo: `WINDOW=0.2`.
- Risk: a faster wrong answer. The equality check in the benchmark plan is part of the test.
- Who: lead.
- Mark: DONE for 0.2 m; TEST FIRST for the sweep.

### 5. Two scans at once on one GPU (TEST FIRST)

- Change: run two walks at the same time on PC 1 (the lead has started two villa scans now).
- Now, measured today 19:55 to 19:56, 25 s of samples while two villa scans ran: GPU "utilisation" averaged 27% (range 0 to 80%), power 25 to 57 W (mean 44 W), SM clock 2460 to 2887 MHz, memory 4.7 to 5.1 GB for both. Each Python main thread was at 99% of one core, total CPU 33 to 43% of 16 threads. Single scan earlier today (not the same job): 90%, 74 W, 2.8 GB.
- Why it can help: nvidia-smi defines utilisation as "percent of time over the past sample period during which one or more kernels was executing" (extract of the nvidia-smi page), so 100% never meant a full GPU. One process waits for the GPU while the other runs numpy, so the GPU idle gaps get used. The upper limit from the profile is the CPU share of a window: 13.3 minus 10.3 = 3.0 s of 13.3 s, about 23%. So two processes can save at most about 1.3 times; they cannot add GPU speed.
- Why it cannot help much: on Windows, kernels from two processes are time-sliced, not run at once. The NVIDIA WSL guide does not mention MPS (extract). I did not read the Windows scheduling pages in full.
- The measured two-scan numbers are not a clean comparison with the single scan: different jobs, short sample. Do not quote "two scans use the GPU better" from this.
- Memory: each process held about 2.4 GB. Dr.Jit's own docstring says the allocation cache "is never released by default, which can be problematic ... when running multiple processes in parallel" (read in full, source). Call `dr.flush_malloc_cache()` between windows if memory climbs. The call is expensive, so test its cost.
- Test: benchmark plan with 1 process and then 2 processes on different halves of the same walk. Compare walk metres per hour in total. Watch `nvidia-smi --query-gpu=memory.used` and the Windows counter `windows gpu mem ... shared usage` in the script (should stay near 0; see item 13).
- Gain: up to about 1.3 times (source: profile arithmetic), real value unknown.
- Undo: run one process.
- Risk: three processes would need about 7.2 GB plus 0.7 GB for the desktop on an 8.15 GB card (arithmetic from measured numbers). The CPU rule from the owner stays: `taskset -c 0-2 nice -n 19` for background work; with two scans give each its own core set.
- Who: lead.
- Mark: TEST FIRST.

### 6. Turn on the memory profile on PC 2 (NEEDS A PERSON at the BIOS)

- Change: in the BIOS, enable EXPO so the RAM runs at its rated 6000 MT/s.
- Now: PC 1 runs 6000 MT/s (measured). PC 2 runs 4800 MT/s on a kit whose part number says 6000 (measured). The ASUS spec page says the board supports EXPO (extract).
- Why: the numpy part of each window (about 23% of the window) is one core working through large arrays. Faster RAM helps memory-bound numpy. Press coverage calls 6000 the Zen 4 sweet spot (not primary, not weighed).
- Gain: unknown, small (estimate). The 7800X3D has a large cache, which hides some RAM speed. Measure before believing it.
- Test: before and after, time `tone_sum` alone on PC 2 and one full window (benchmark plan). I could not run a CPU benchmark on PC 2 under the read-only rule.
- Undo: set the memory profile back to Auto in the BIOS.
- Risk: low; if the PC fails to boot, clear CMOS with the board button. AMD's own EXPO page could not be opened (blocked), so the stability and warranty wording is unread.
- Who: a person at the PC.
- Mark: NEEDS A PERSON, then TEST FIRST.

### 7. Remove the leftover Defender exclusions (OWNER DECIDES, 2 minutes)

- Change: delete the folder exclusions whose folders no longer exist.
- Now: PC 1 excludes `C:\Users\<user>\Desktop\SRBMiner-Multi-3-4-6-win64` and its inner folder `SRBMiner-Multi-3-4-6` (a crypto miner). Both folders are gone and no miner process runs (script: `exists on disk: False`, `miner process running = False`). PC 2 excludes `C:\Program Files (x86)\Steam\steamapps\common\Call of Duty HQ`, also missing.
- Why: an excluded folder is not scanned (Microsoft page). Anyone, or any program, who can put a file in that path gets a place Defender will not look.
- Gain: security, no speed gain. Defender used 219 s (PC 1) and 241 s (PC 2) of CPU in 1.3 h, which is the same on the idle PC, so scans are not tied to the work.
- Test: after removal, `Get-MpPreference | Select -Expand ExclusionPath` lists none of them.
- Undo: `Add-MpPreference -ExclusionPath '<path>'`.
- Risk: none for the lab. Tamper protection is on; if the command is refused, use Windows Security > Virus and threat protection > Manage settings > Exclusions.
- Who: owner or lead with admin rights. Run in an administrator PowerShell:

```powershell
Remove-MpPreference -ExclusionPath 'C:\Users\<user>\Desktop\SRBMiner-Multi-3-4-6-win64','C:\Users\<user>\Desktop\SRBMiner-Multi-3-4-6-win64\SRBMiner-Multi-3-4-6'
```

- Mark: OWNER DECIDES.

### 8. Stop restarts in the middle of a run (OWNER DECIDES)

- Change: set active hours to cover the hours scans run, and install updates by hand between campaigns.
- Now: active hours 10 to 23 on PC 1 and 7 to 22 on PC 2; no restart policy set; no pending reboot (measured). 29 and 35 restart or power-off events in 30 days (measured, includes shutdowns by a person).
- Why: Microsoft says restarts normally happen outside active hours, and the longest active-hours range is 18 hours (partly read). Overnight is outside the current hours on both PCs, so an update restart can land in an overnight run.
- Caveat from the page: the policy "No auto-restart with logged on users" can delay updates for ever and "doesn't work exactly as per description". Do not rely on it.
- Gain: fewer lost runs (estimate). Item 3 limits the loss anyway.
- Test: after the change, `Settings > Windows Update` shows the new hours; read `active hours =` in the script.
- Undo: set the old hours.
- Risk: delaying security updates too long. Install them by hand at a time you choose.
- Who: owner, by hand in Settings.
- Mark: OWNER DECIDES.

### 9. Split the 10.3 s into compile time and run time (TEST FIRST)

- Change: wrap one `run_window` call in Dr.Jit's kernel history and print it.
- Now: 10.3 of 13.3 s inside `shrink()`, treated as GPU time (profile). It could include kernel compile on the first window.
- Why: Dr.Jit evaluates lazily, so the wait in `shrink()` holds both compile and run. The kernel history entry has `execution_time` (device timer), `backend_time` (compile, 0.0 when cached), `codegen_time` and `cache_hit` (read in full, source).
- Gain: tells whether warming the kernel cache matters. If `backend_time` is large only for window 0, compile is a one-time cost and later windows are pure GPU time. Unknown now.
- Test (add to a test copy, not the production file):

```python
import drjit as dr
with dr.kernel_history() as kh:
    H, n = run_window(xml, objs, tw, rw, depth, rays)
for k in kh:
    print(k.type, k.size, "run ms", k.execution_time, "compile ms", k.backend_time, "cache hit", k.cache_hit)
```

  Compare the sum of run ms with the 10.3 s. Read the entries only after the window, since reading them waits for the GPU.
- Undo: remove the lines.
- Risk: none. Dr.Jit's on-disk cache is `~/.drjit` (extract of the Dr.Jit page) and survives WSL restarts, because it lives on the Linux disk. The script prints its size.
- Who: lead.
- Mark: TEST FIRST.

### 10. Keep WSL alive without a held session (TEST FIRST)

- Change: in `%UserProfile%\.wslconfig` add a `[general]` section with `instanceIdleTimeout=-1`, then `wsl --shutdown` between runs only.
- Now: no `.wslconfig` on PC 1 (measured). Microsoft page (full): `instanceIdleTimeout` default 15000 ms, "-1 disables auto shutdown"; `vmIdleTimeout` default 60000 ms. systemd is already on in `/etc/wsl.conf` (measured).
- Why: the project note says WSL stops when no session is attached. If a Wi-Fi blip ends the SSH session, the scan dies. Whether a running job counts as "idle" in the page's wording I did not verify, so test it.
- Gain: fewer lost runs (estimate).
- Test: start `sleep 900` in a `setsid nohup` job, close the SSH session, wait 2 minutes, then `wsl -l -v` from a new session. If the job is still there, it works. Do this on PC 1 only when no scan runs, because `wsl --shutdown` kills every scan.
- Undo: delete the file, `wsl --shutdown`.
- Risk: a changed setting needs a WSL restart (the page's "8 second rule"). Never do it mid-run.
- Who: lead, when PC 1 is free.
- Mark: TEST FIRST.

### 11. Move the screen to the motherboard output (OWNER DECIDES, NEEDS A PERSON)

- Change: plug the monitor into the motherboard video port, so the AMD integrated graphics draws the desktop and the RTX 5060 does only the traces.
- Now: `display_active = Enabled` on both; both PCs list "AMD Radeon(TM) Graphics" as a second adapter (measured). PC 2 idle with the desktop only: 730 MiB of 8151 MiB used on the RTX 5060 (measured).
- Why: it frees about 0.7 GB (9% of the card) and removes display work from the GPU. With about 2.4 GB per scan, 0.7 GB decides whether three scans fit (arithmetic).
- Gain: 0.7 GB memory (measured on PC 2); speed gain unknown and probably small.
- Test: after moving the cable, `memory.used` on an idle PC drops from about 730 MiB; `display_active` becomes Disabled.
- Undo: move the cable back.
- Risk: the BIOS may need the integrated graphics on; the lab PCs are used through SSH so a dark screen is fine. The owner decides whether the screen is needed on the RTX.
- Who: a person.
- Mark: OWNER DECIDES.

### 12. Remove game launchers from startup (OWNER DECIDES)

- Change: switch off auto-start for Steam, Epic, Riot Client, Riot Vanguard, Discord, Opera GX, Roblox, Avast Browser, game updaters and similar on both PCs.
- Now: 28 startup items on PC 1 (list includes Riot Vanguard, a kernel-mode anti-cheat driver) and 20 on PC 2 (measured).
- Why: they take memory and background time. I measured no CPU cost tied to a scan.
- Gain: unmeasured, probably under 1% (estimate). The real gain is fewer surprises: updates and pop-ups on a lab PC.
- Test: `startup items =` in the script, and free RAM.
- Undo: re-enable in Task Manager > Startup apps.
- Risk: none.
- Who: owner.
- Mark: OWNER DECIDES.

### 13. Check the GPU does not spill into system RAM (TEST FIRST)

- Change: watch, and if needed set "CUDA - Sysmem Fallback Policy" to "Prefer No Sysmem Fallback" in the NVIDIA Control Panel.
- Now: the old scan used 7.85 of 8.15 GB (lead). Windows counter on PC 1 right now: dedicated 5153 MB, shared 207 MB (measured, two scans).
- Why: when dedicated memory is full, newer Windows drivers can place CUDA data in system RAM over a PCIe x8 link, which is much slower. NVIDIA's own article was blocked (403), so the exact rule is unread. This may be part of why the old 2.0 m windows were slow (not proven).
- Gain: unknown.
- Test: during a heavy window, read `windows gpu mem ... shared usage` from the script. If it grows past a few hundred MB, narrow the window or run fewer processes.
- Undo: set the policy back to the default.
- Risk: with "no fallback", an over-full run fails with an out-of-memory error instead of slowing down. That is better for a lab, because it is visible.
- Who: a person at the NVIDIA Control Panel, or the lead after reading the NVIDIA page.
- Mark: TEST FIRST.

### 14. Same driver on both PCs (OWNER DECIDES)

- Change: install one driver version on both. PC 1 has 621.40, PC 2 has 616.56 (measured).
- Why: results from the two PCs should be comparable. The driver can change OptiX code generation and results.
- Gain: none in speed (unknown). The benefit is that a difference between PCs is not caused by the driver.
- Test: run the same window on both and compare results (benchmark plan). NVIDIA release notes were not read. Do not install the Linux driver inside WSL: the NVIDIA guide says installing one overwrites the mapped Windows driver (extract).
- Undo: reinstall the old driver.
- Risk: a reboot; never mid-run.
- Who: lead or a person.
- Mark: OWNER DECIDES.

### 15. GPU scheduling setting (TEST FIRST, low value)

- Change: Settings > System > Display > Graphics > Default graphics settings > Hardware-accelerated GPU scheduling.
- Now: PC 1 `HwSchMode = 1` (off); PC 2 not set (measured).
- Why: Microsoft's blog says it is meant to cut scheduling overhead, that "users should not notice any significant changes", and gives no measured gain (extract). The workload is one process launching large kernels, which is the case where scheduling overhead matters least.
- Gain: none expected (source says no significant change). Test only if everything above is done.
- Test: benchmark plan, three repeats each way.
- Undo: switch it back and restart.
- Risk: restart needed; CUDA and OptiX behaviour changes with it have not been checked by me.
- Who: a person or the lead (restart).
- Mark: TEST FIRST.

### 16. WSL memory and CPU limits (TEST FIRST only if needed)

- Change: `.wslconfig` with `memory=` and `processors=`.
- Now: the VM sees 16 CPUs and 15.9 GB with 4 GB swap, which is the page's default of 50% of RAM (measured; page read in full). During two scans the VM used about 2 GB.
- Why: only matters if processes need more than the default, for example the 12 GB trace from the project notes.
- Gain: none now.
- Test: look at `MemAvailable` in the script.
- Undo: delete the file and `wsl --shutdown`.
- Risk: a limit that is too low gets the process killed.
- Mark: LEAVE ALONE until memory runs short.

### 17. Lighting and fan services (OWNER DECIDES, tiny)

- Now: ASUS Lighting 390 s and fan control 378 s CPU in 1.3 h on PC 1 (386 s and 387 s on PC 2). That is about 8% of one core each, about 0.5% of 16 threads (arithmetic from measured seconds).
- Gain: under 1%. The fan service keeps the cooling curve, so leave it. Lighting can be switched off in the ASUS app if the owner wants.
- Mark: LEAVE ALONE for the fan service; OWNER DECIDES for lighting.

## LEAVE ALONE: popular tweaks that do nothing here

| Tweak | Why it does nothing, with the number |
|---|---|
| Power plan to High performance or Ultimate | Already High performance, max state 100%, boost aggressive (2), energy preference 0, parking off (measured). The CPU ran at 113% of nominal under load (measured). |
| Raise the GPU power limit, overclock, lock clocks | GPU drew 25 to 57 W of 155 W while scanning, SM clock 2460 to 2887 of 3090 MHz, no power or thermal limit active (measured). The nvidia-smi page says all "Not Active" means "clocks are running as high as possible". The "Reliability" reason is normal at top boost (not read in detail). Temperature 41 C. Note: PC 1 shows 83 s of total "SW power capping" since the driver loaded and PC 2 0.3 s, so the card did touch its limit at some earlier moment, but not in the samples taken today. |
| PCIe settings | Link is gen 4 x8 on PC 1 under load; this is the maximum of the card (x8) and the board (the ASUS page lists a PCIe 4.0 x16 slot). PC 2 shows gen 1 at idle, which is normal saving at P8. Link power saving is already off. |
| TDR delay and TDR level | Microsoft says end users should not change these keys (page read in full). 0 GPU resets in 14 days on both PCs (measured). |
| Persistence mode, compute mode, ECC | The NVIDIA WSL guide says modifiable state features "will not be supported" in WSL (extract). |
| Process priority, "background" throttling | Microsoft's QoS page (read in full): Low and Utility levels only pick efficient clocks on battery. These are desktops on AC. WSL's VM process runs at Normal priority (measured). No benefit expected. |
| Defender off or folder exclusions for speed | Defender used 219 to 241 s of CPU in 1.3 h on both, the idle PC the same as the busy one (measured). The data lives on the Linux disk, which Microsoft says is the fast place (page read in full). Excluding folders blocks scanning there; see item 7 for the leftovers. |
| Dev Drive and Defender performance mode | It works only on a Dev Drive volume, not on C: or the Linux disk (page partly read). |
| Windows Search and SysMain off | Both are running; no CPU use showed in the top processes (measured). |
| Bigger pagefile | 156 MB and 139 MB used (measured). |
| `CUDA_MODULE_LOADING`, `CUDA_CACHE_*` | Default is lazy loading and a 1 GiB cache (extract). Dr.Jit reuses the NVIDIA compute cache (extract). Nothing measured says startup is a problem. Check item 9 first. |
| Spin or yield settings for the CUDA wait | The main Python thread shows 99% of a core while waiting. NVIDIA's context-flag text says the default is to spin when there are fewer contexts than CPUs (extract). It uses a core, but 16 threads are available and total CPU was 33 to 43%. It costs electricity, not time. |
| WSL `.wslconfig` memory and processors | Defaults give 16 CPUs and 15.9 GB (measured). See item 16. |
| Game Mode, Xbox bar, visual effects | Not measured, no evidence they matter for a headless job. Unread. |
| Updating WSL during campaigns | The NVIDIA guide says to keep the WSL kernel current. PC 1 is on 2.7.11.0 with kernel 6.18.33.2. Update between campaigns only; an update restarts WSL. |

## OWNER DECIDES: security features

### Memory integrity and virtualization-based security (VBS)

- Now: VBS running, memory integrity on, on both PCs (measured). Hypervisor present: True.
- What it does: it runs the kernel's code checks inside the hypervisor. It blocks kernel-mode malware and drivers on Microsoft's blocklist (page read in full).
- Cost: Microsoft says memory integrity "works better" on AMD Zen 2 and newer because of a hardware feature (page read in full). The 7800X3D is Zen 4. I measured no cost on this workload and did not run a with-and-without test.
- WSL2 runs on the Windows hypervisor in any case, so switching memory integrity off would not remove the hypervisor.
- Recommendation: leave it on. If the owner wants a number, turn it off on PC 2 only, run the benchmark plan, and compare. The change needs a restart and weakens the PC; the cost of a wrong answer is higher than the likely gain. I do not recommend turning it off as a default.

### Defender real-time protection

- Now: on, tamper protected, scan CPU cap 50%, scans only when idle (measured).
- Recommendation: leave it on. See item 7 for the exclusion cleanup. Excluding the WSL disk file or the whole Linux folder is not worth it: no measured cost.

### SRBMiner exclusion on PC 1

PC 1 has Defender exclusions for a folder named `SRBMiner-Multi` on the desktop (a crypto miner), two path entries. The folder is gone and nothing of that name is running. The exclusions are a leftover hole. Remove them (item 7). It is worth asking whether someone else uses that PC, since a miner was there at some point.

## Benchmark plan: same stretch, before and after each change

The scan code has a fixed stretch: `python sim/walk.py speed <depth> <rays>` runs window 5 of case `A_bnd` only (`run("A_bnd", only={5})` in `sim/walk.py`). Use it.

Rules:

1. One scan on the GPU at a time (unless the change under test is two scans). Check first that `nvidia-smi` shows no other compute process and `memory.used` is near the idle level.
2. Pin the same way every time: `OMP_NUM_THREADS=1 taskset -c 0-2 nice -n 19`.
3. Set `TAG` so each run writes its own file in the data folder: `walk_A_bnd<TAG>.npz`.
4. Record `pc_perf_read.ps1` output before and after the change, and `diff` it, so you know what really changed.
5. Sionna says a fixed seed does not give identical results unless the solver is built with `deterministic=True` (page extract). So measure run-to-run noise first.

Steps:

```bash
cd ~/clew-claude && source env.sh
for i in 1 2 3; do
  TAG=_base$i OMP_NUM_THREADS=1 taskset -c 0-2 nice -n 19 \
    /usr/bin/time -f "wall %e s" python -u sim/walk.py speed 8 20000 2>&1 | tail -3
done
```

Time to compare is the `done ... s` line the script prints plus the wall time; take the median of three. Then change one thing and repeat with `TAG=_new$i`.

Equality check (run on the data folder, base1 against base2 gives the noise floor; base1 against new1 is the test):

```bash
python - walk_A_bnd_base1.npz walk_A_bnd_base2.npz <<'EOF'
import sys, numpy as np
a, b = np.load(sys.argv[1]), np.load(sys.argv[2])
Ha, Hb = a["H"], b["H"]
assert Ha.shape == Hb.shape, (Ha.shape, Hb.shape)
assert np.allclose(a["tx"], b["tx"]) and np.allclose(a["rx"], b["rx"])
print("rel max", np.abs(Ha - Hb).max() / np.abs(Ha).max(), "rel rms", np.linalg.norm(Ha - Hb) / np.linalg.norm(Ha))
EOF
```

Accept a change only if both numbers against the baseline are no larger than about twice the base1-versus-base2 numbers, and the pair count and positions match exactly. If the base runs are already identical to the last bit, then require identical. A speed gain counts only if it passes both.

What to compare for each item:

| Item | Number to compare |
|---|---|
| 4 window width | seconds per metre of walk; `memory.used` peak |
| 5 two scans | total metres per hour of both against one; shared GPU memory counter |
| 6 EXPO | wall time of one window; time of `tone_sum` alone |
| 9 kernel history | sum of run ms against 10.3 s |
| 11 screen on the iGPU | idle `memory.used` |
| 13 sysmem fallback | `shared usage` during a heavy window |
| 15 GPU scheduling | median wall time |

## STOPPED

- Pages blocked, logged in `LINKS_FOR_YOU.md`: NVIDIA article 5490 (403), AMD EXPO page (timeout), AMD 7800X3D page (timeout).
- Dropped because of the time stop at 20:12 and listed as unread: NVIDIA MPS docs, OptiX docs, NVIDIA driver release notes, WSL release notes, AMD chipset and V-Cache driver notes, Sionna performance guidance beyond the PathSolver page, Windows scheduling pages on GPU time slicing, Microsoft Defender performance analyser page, Wi-Fi power pages.
- Nvidia-smi page: only the first 100000 of 192209 characters were read.
- Dr.Jit reference: the web page was too large; I read the source docstrings for the functions listed in the reading log, not the whole file.
- A CPU or RAM benchmark on PC 2 was not run (read-only rule). EXPO gain is an estimate.
- `pc_perf_read.ps1`: on PC 2 the WSL lines print as spaced letters (the Windows stub message is UTF-16); the meaning is "not installed". The first full run worked on both PCs (all values in this file were checked against it, 20:01). Four later versions that added WSL reads inside the Ubuntu distro hung on both PCs and were killed by a timeout (cause not found; a `wsl.exe` call that reads the script from standard input is my guess, unproven). The final version reads only Windows-side WSL facts. The in-distro numbers (16 CPUs, 15.9 GB, 4 GB swap, kernel 6.18.33.2, two scan processes at 99% of a core each) came from separate read-only ssh commands, not from the script.
- Two-scan GPU numbers are a 25 s sample of two different jobs, not a controlled test.
