from __future__ import annotations

import json
import os
import platform
import re
import shutil
import subprocess
from pathlib import Path

from .models import (
    CPUInfo,
    DisplayInfo,
    GPUInfo,
    MotherboardInfo,
    RAMInfo,
    RAMStick,
    StorageDrive,
    SystemProfile,
)


def _run_cmd(cmd: list[str], timeout: float = 4.0) -> str:
    try:
        return subprocess.check_output(
            cmd,
            text=True,
            encoding="utf-8",
            errors="ignore",
            stderr=subprocess.DEVNULL,
            timeout=timeout,
        ).strip()
    except Exception:
        return ""


def _run_ps_json(ps_script: str, timeout: float = 5.0) -> list[dict]:
    if os.name != "nt":
        return []
    full_cmd = [
        "powershell",
        "-NoProfile",
        "-ExecutionPolicy",
        "Bypass",
        "-Command",
        f"$OutputEncoding = [Console]::OutputEncoding = [System.Text.Encoding]::UTF8; {ps_script} | ConvertTo-Json -Compress -Depth 3",
    ]
    raw = _run_cmd(full_cmd, timeout=timeout)
    if not raw:
        return []
    try:
        parsed = json.loads(raw)
        if isinstance(parsed, list):
            return [item for item in parsed if isinstance(item, dict)]
        if isinstance(parsed, dict):
            return [parsed]
    except json.JSONDecodeError:
        pass
    return []


def _fallback_total_ram_gb() -> float:
    try:
        if hasattr(os, "sysconf") and "SC_PHYS_PAGES" in os.sysconf_names and "SC_PAGE_SIZE" in os.sysconf_names:
            pages = os.sysconf("SC_PHYS_PAGES")
            page_size = os.sysconf("SC_PAGE_SIZE")
            if pages > 0 and page_size > 0:
                return round((pages * page_size) / (1024**3), 1)
    except Exception:
        pass
    return 16.0


def _infer_socket_and_chipset(cpu_name: str, board_model: str, raw_socket: str = "") -> tuple[str, str]:
    text = f"{cpu_name} {board_model} {raw_socket}".upper()

    chipset = "Standard"
    chipset_patterns = [
        r"\b(X870E|X870|B850|B840|X670E|X670|B650E|B650|A620)\b",
        r"\b(X570|B550|A520|X470|B450|X370|B350|A320)\b",
        r"\b(Z890|B860|H810)\b",
        r"\b(Z790|B760|H770|Z690|B660|H670|H610)\b",
        r"\b(Z590|B560|H570|H510|Z490|B460|H470|H410)\b",
        r"\b(Z390|Z370|B365|B360|H370|H310)\b",
    ]
    for pat in chipset_patterns:
        m = re.search(pat, text)
        if m:
            chipset = m.group(1)
            break

    if any(c in chipset for c in ("870", "850", "840", "670", "650", "620")) or "AM5" in text:
        return "AM5", chipset
    if any(c in chipset for c in ("570", "550", "520", "470", "450", "370", "350", "320")) or "AM4" in text:
        return "AM4", chipset
    if any(c in chipset for c in ("890", "860", "810")) or "1851" in text:
        return "LGA1851", chipset
    if any(c in chipset for c in ("790", "760", "770", "690", "660", "670", "610")) or "1700" in text:
        return "LGA1700", chipset
    if any(c in chipset for c in ("590", "560", "510", "490", "460", "410")) or "1200" in text:
        return "LGA1200", chipset
    if any(c in chipset for c in ("390", "370", "365", "360", "310")) or "1151" in text:
        return "LGA1151", chipset

    if "RYZEN" in text:
        m = re.search(r"RYZEN\s+[3579]\s+(\d{4})", text)
        if m:
            series = int(m.group(1))
            if series >= 7000:
                return "AM5", chipset
            return "AM4", chipset
    if "CORE" in text and "ULTRA" in text:
        return "LGA1851", chipset
    if "INTEL" in text or "CORE" in text:
        m = re.search(r"I[3579]-(\d{4,5})", text)
        if m:
            gen_num = int(m.group(1))
            if gen_num >= 12000:
                return "LGA1700", chipset
            if gen_num >= 10000:
                return "LGA1200", chipset
            if gen_num >= 8000:
                return "LGA1151", chipset
    if "APPLE M" in text:
        return "Apple Silicon (SoC)", "Unified SoC"

    return (raw_socket.strip() or "Unknown"), chipset


def _probe_nvidia_smi() -> dict[str, tuple[float, str]]:
    """Query nvidia-smi for accurate VRAM (MB -> GB) and driver version."""
    if not shutil.which("nvidia-smi"):
        return {}
    out = _run_cmd(
        ["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader,nounits"],
        timeout=3.0,
    )
    results: dict[str, tuple[float, str]] = {}
    for line in out.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) >= 3:
            name = parts[0]
            try:
                vram_gb = round(float(parts[1]) / 1024.0, 1)
            except ValueError:
                vram_gb = 0.0
            results[name.lower()] = (vram_gb, parts[2])
    return results


def _probe_windows() -> SystemProfile:
    cpu_rows = _run_ps_json(
        "Get-CimInstance Win32_Processor | Select-Object Name,Manufacturer,NumberOfCores,NumberOfLogicalProcessors,MaxClockSpeed,SocketDesignation,L3CacheSize"
    )
    board_rows = _run_ps_json(
        "Get-CimInstance Win32_BaseBoard | Select-Object Manufacturer,Product"
    )
    bios_rows = _run_ps_json(
        "Get-CimInstance Win32_BIOS | Select-Object SMBIOSBIOSVersion"
    )
    gpu_rows = _run_ps_json(
        "Get-CimInstance Win32_VideoController | Select-Object Name,AdapterRAM,DriverVersion,CurrentHorizontalResolution,CurrentVerticalResolution,CurrentRefreshRate"
    )
    reg_vram_rows = _run_ps_json(
        "Get-ItemProperty -Path 'HKLM:\SYSTEM\ControlSet001\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}\0*' -ErrorAction SilentlyContinue | Select-Object DriverDesc,'HardwareInformation.qwMemorySize'"
    )
    ram_rows = _run_ps_json(
        "Get-CimInstance Win32_PhysicalMemory | Select-Object DeviceLocator,Capacity,ConfiguredClockSpeed,Speed,Manufacturer,SMBIOSMemoryType"
    )
    disk_rows = _run_ps_json(
        "Get-PhysicalDisk | Select-Object FriendlyName,MediaType,BusType,Size"
    )

    c0 = cpu_rows[0] if cpu_rows else {}
    cpu_name = str(c0.get("Name") or platform.processor() or "Unknown CPU").strip()
    cpu_vendor = "AMD" if "AMD" in cpu_name.upper() else ("Intel" if "INTEL" in cpu_name.upper() else str(c0.get("Manufacturer", "Unknown")))
    log_threads = int(c0.get("NumberOfLogicalProcessors") or os.cpu_count() or 4)
    phys_cores = int(c0.get("NumberOfCores") or max(1, log_threads // 2))
    max_mhz = int(c0.get("MaxClockSpeed") or 0)
    l3_kb = float(c0.get("L3CacheSize") or 0)

    b0 = board_rows[0] if board_rows else {}
    board_mfg = str(b0.get("Manufacturer") or "Unknown").strip()
    board_model = str(b0.get("Product") or "Unknown").strip()
    bios_ver = str((bios_rows[0].get("SMBIOSBIOSVersion") if bios_rows else "") or "Unknown").strip()
    socket, chipset = _infer_socket_and_chipset(cpu_name, board_model, str(c0.get("SocketDesignation", "")))

    cpu = CPUInfo(
        name=cpu_name,
        vendor=cpu_vendor,
        physical_cores=phys_cores,
        logical_threads=log_threads,
        base_clock_mhz=max_mhz,
        max_clock_mhz=max_mhz,
        socket=socket,
        l3_cache_mb=round(l3_kb / 1024.0, 1) if l3_kb > 0 else 0.0,
    )
    motherboard = MotherboardInfo(
        manufacturer=board_mfg,
        model=board_model,
        chipset=chipset,
        socket=socket,
        bios_version=bios_ver,
    )

    nv_map = _probe_nvidia_smi()
    reg_vram_map: dict[str, float] = {}
    for r in reg_vram_rows:
        desc = str(r.get("DriverDesc") or "").strip().lower()
        qw = r.get("HardwareInformation.qwMemorySize")
        if desc and isinstance(qw, (int, float)) and qw > 0:
            reg_vram_map[desc] = round(float(qw) / (1024**3), 1)

    gpus: list[GPUInfo] = []
    displays: list[DisplayInfo] = []
    for g in gpu_rows:
        gname = str(g.get("Name") or "Unknown GPU").strip()
        if any(skip in gname.lower() for skip in ("microsoft basic", "parsec", "virtual", "remote")):
            continue
        g_low = gname.lower()
        vendor = (
            "NVIDIA" if "nvidia" in g_low or "geforce" in g_low
            else ("AMD" if "amd" in g_low or "radeon" in g_low else ("Intel" if "intel" in g_low else "Unknown"))
        )
        is_igpu = any(
            tag in g_low
            for tag in ("uhd graphics", "iris", "radeon(tm) graphics", "vega 8", "vega 7", "vega 11")
        ) and not any(d in g_low for d in ("rtx", "gtx", "rx ", "arc a", "arc b"))

        vram_gb = 0.0
        driver = str(g.get("DriverVersion") or "Unknown")
        for nv_name, (nv_vram, nv_drv) in nv_map.items():
            if nv_name in g_low or g_low in nv_name:
                vram_gb = nv_vram
                driver = nv_drv
                break
        if vram_gb == 0.0 and g_low in reg_vram_map:
            vram_gb = reg_vram_map[g_low]
        if vram_gb == 0.0:
            raw_ram = g.get("AdapterRAM")
            if isinstance(raw_ram, (int, float)) and raw_ram > 0:
                vram_gb = round(float(raw_ram) / (1024**3), 1)

        gpus.append(
            GPUInfo(
                name=gname,
                vendor=vendor,
                vram_gb=vram_gb,
                driver_version=driver,
                is_integrated=is_igpu,
            )
        )

        w = g.get("CurrentHorizontalResolution")
        h = g.get("CurrentVerticalResolution")
        hz = g.get("CurrentRefreshRate")
        if isinstance(w, int) and isinstance(h, int) and w > 0 and h > 0:
            displays.append(
                DisplayInfo(
                    name=f"Primary Display ({gname})",
                    width=w,
                    height=h,
                    refresh_hz=int(hz) if isinstance(hz, int) and hz > 0 else 60,
                )
            )

    if not gpus:
        gpus.append(GPUInfo(name="Unknown Display Adapter", vendor="Unknown", vram_gb=0.0))
    if not displays:
        displays.append(DisplayInfo(name="Primary Monitor", width=1920, height=1080, refresh_hz=60))

    sticks: list[RAMStick] = []
    for idx, r in enumerate(ram_rows, start=1):
        cap_bytes = float(r.get("Capacity") or 0)
        cap_gb = round(cap_bytes / (1024**3), 1)
        spd = int(r.get("ConfiguredClockSpeed") or r.get("Speed") or 0)
        smbios_type = int(r.get("SMBIOSMemoryType") or 0)
        ddr = "DDR5" if (smbios_type == 34 or spd >= 4400) else ("DDR4" if (smbios_type == 26 or spd >= 2000) else "DDR3/Other")
        sticks.append(
            RAMStick(
                slot=str(r.get("DeviceLocator") or f"DIMM {idx}").strip(),
                capacity_gb=cap_gb,
                speed_mhz=spd,
                manufacturer=str(r.get("Manufacturer") or "Unknown").strip(),
                ddr_type=ddr,
            )
        )

    if sticks:
        total_ram = round(sum(s.capacity_gb for s in sticks), 1)
        stick_count = len(sticks)
        speed_mhz = max(s.speed_mhz for s in sticks)
        ddr_type = sticks[0].ddr_type
    else:
        total_ram = _fallback_total_ram_gb()
        stick_count = 2 if total_ram >= 16 else 1
        speed_mhz = 0
        ddr_type = "DDR4/DDR5"

    if stick_count == 1:
        channel_mode = "Single-Channel (1 stick)"
    elif stick_count in (2, 4):
        channel_mode = f"Dual-Channel ({stick_count} sticks)"
    else:
        channel_mode = f"Asymmetric ({stick_count} sticks)"

    ram = RAMInfo(
        total_gb=total_ram,
        stick_count=stick_count,
        speed_mhz=speed_mhz,
        ddr_type=ddr_type,
        channel_mode=channel_mode,
        sticks=sticks,
    )

    storage: list[StorageDrive] = []
    for d in disk_rows:
        dname = str(d.get("FriendlyName") or "Storage Drive").strip()
        size_gb = round(float(d.get("Size") or 0) / (1000**3), 1)
        bus = str(d.get("BusType") or "Unknown").upper()
        mtype_raw = str(d.get("MediaType") or "Unknown").upper()
        if "NVME" in bus:
            media_label = "NVMe SSD"
        elif "SSD" in mtype_raw or "SOLID" in mtype_raw:
            media_label = "SATA SSD"
        elif "HDD" in mtype_raw or "HARD" in mtype_raw:
            media_label = "HDD (Mechanical)"
        else:
            media_label = f"{bus} Drive"
        if size_gb > 0:
            storage.append(StorageDrive(name=dname, capacity_gb=size_gb, media_type=media_label, bus_type=bus))

    if not storage:
        disk_gb = round(shutil.disk_usage("C:/").total / (1000**3), 1)
        storage.append(StorageDrive(name="Primary System Volume", capacity_gb=disk_gb, media_type="SSD/Disk", bus_type="Unknown"))

    return SystemProfile(
        os_name=f"{platform.system()} {platform.release()}",
        hostname=platform.node(),
        cpu=cpu,
        gpus=gpus,
        ram=ram,
        motherboard=motherboard,
        storage=storage,
        displays=displays,
    )


def _probe_linux() -> SystemProfile:
    cpu_name = platform.processor() or "Unknown CPU"
    l3_mb = 0.0
    max_mhz = 0
    phys_cores = 0
    if Path("/proc/cpuinfo").is_file():
        txt = Path("/proc/cpuinfo").read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"(?m)^model name\s*:\s*(.+)$", txt)
        if m:
            cpu_name = m.group(1).strip()
        c_match = re.search(r"(?m)^cache size\s*:\s*(\d+)\s*KB", txt)
        if c_match:
            l3_mb = round(int(c_match.group(1)) / 1024.0, 1)
        mhz_matches = [float(x) for x in re.findall(r"(?m)^cpu MHz\s*:\s*(\d+(?:\.\d+)?)", txt)]
        if mhz_matches:
            max_mhz = round(max(mhz_matches))
        core_match = re.search(r"(?m)^cpu cores\s*:\s*(\d+)", txt)
        if core_match:
            phys_cores = int(core_match.group(1))

    log_threads = os.cpu_count() or 4
    if phys_cores <= 0:
        phys_cores = max(1, log_threads // 2)

    dmi = Path("/sys/devices/virtual/dmi/id")
    board_mfg = (dmi / "board_vendor").read_text(errors="ignore").strip() if (dmi / "board_vendor").is_file() else "Unknown"
    board_model = (dmi / "board_name").read_text(errors="ignore").strip() if (dmi / "board_name").is_file() else "Unknown"
    bios_ver = (dmi / "bios_version").read_text(errors="ignore").strip() if (dmi / "bios_version").is_file() else "Unknown"

    socket, chipset = _infer_socket_and_chipset(cpu_name, board_model)
    cpu_vendor = "AMD" if "AMD" in cpu_name.upper() else ("Intel" if "INTEL" in cpu_name.upper() else "Unknown")

    cpu = CPUInfo(
        name=cpu_name,
        vendor=cpu_vendor,
        physical_cores=phys_cores,
        logical_threads=log_threads,
        base_clock_mhz=max_mhz,
        max_clock_mhz=max_mhz,
        socket=socket,
        l3_cache_mb=l3_mb,
    )
    motherboard = MotherboardInfo(
        manufacturer=board_mfg or "Unknown",
        model=board_model or "Unknown",
        chipset=chipset,
        socket=socket,
        bios_version=bios_ver or "Unknown",
    )

    gpus: list[GPUInfo] = []
    nv_map = _probe_nvidia_smi()
    for nv_name, (nv_vram, nv_drv) in nv_map.items():
        gpus.append(GPUInfo(name=nv_name.upper(), vendor="NVIDIA", vram_gb=nv_vram, driver_version=nv_drv, is_integrated=False))

    if not gpus and shutil.which("lspci"):
        lspci_out = _run_cmd(["lspci"])
        for line in lspci_out.splitlines():
            if any(k in line for k in ("VGA compatible controller", "3D controller")):
                desc = line.split(":", 2)[-1].strip()
                vendor = "AMD" if "AMD" in desc.upper() else ("Intel" if "INTEL" in desc.upper() else ("NVIDIA" if "NVIDIA" in desc.upper() else "Unknown"))
                gpus.append(GPUInfo(name=desc, vendor=vendor, vram_gb=0.0))

    if not gpus:
        gpus.append(GPUInfo(name="Integrated / Virtual Display Adapter", vendor="Unknown", vram_gb=0.0, is_integrated=True))

    total_ram = _fallback_total_ram_gb()
    if Path("/proc/meminfo").is_file():
        mem_txt = Path("/proc/meminfo").read_text(encoding="utf-8", errors="ignore")
        m_mem = re.search(r"(?m)^MemTotal:\s*(\d+)\s*kB", mem_txt)
        if m_mem:
            total_ram = round(int(m_mem.group(1)) / (1024**2), 1)

    ram = RAMInfo(
        total_gb=total_ram,
        stick_count=2 if total_ram >= 16 else 1,
        speed_mhz=0,
        ddr_type="DDR5" if socket in ("AM5", "LGA1851") else "DDR4",
        channel_mode="Dual-Channel (estimated)" if total_ram >= 16 else "Single-Channel (estimated)",
    )

    storage: list[StorageDrive] = []
    if shutil.which("lsblk"):
        lsblk_out = _run_cmd(["lsblk", "-b", "-d", "-n", "-o", "NAME,MODEL,SIZE,ROTA,TRAN"])
        for line in lsblk_out.splitlines():
            parts = line.split()
            if len(parts) >= 4 and not parts[0].startswith(("loop", "ram", "zram")):
                name = parts[0]
                try:
                    size_gb = round(int(parts[-3]) / (1000**3), 1)
                except ValueError:
                    size_gb = 0.0
                rota = parts[-2]
                tran = parts[-1].upper() if len(parts) >= 5 else "SATA"
                model = " ".join(parts[1:-3]).strip() or name
                media = "NVMe SSD" if "NVME" in tran else ("HDD (Mechanical)" if rota == "1" else "SATA SSD")
                if size_gb > 0:
                    storage.append(StorageDrive(name=model, capacity_gb=size_gb, media_type=media, bus_type=tran))

    if not storage:
        disk_gb = round(shutil.disk_usage("/").total / (1000**3), 1)
        storage.append(StorageDrive(name="Root Filesystem", capacity_gb=disk_gb, media_type="SSD/Disk", bus_type="Unknown"))

    displays = [DisplayInfo(name="Primary Display", width=1920, height=1080, refresh_hz=60)]
    if shutil.which("xrandr"):
        xr = _run_cmd(["xrandr", "--current"])
        m = re.search(r"(\d{3,4})x(\d{3,4})\s+(\d+\.\d+)\*", xr)
        if m:
            displays = [DisplayInfo(name="X11 Primary Display", width=int(m.group(1)), height=int(m.group(2)), refresh_hz=round(float(m.group(3))))]

    return SystemProfile(
        os_name=f"{platform.system()} {platform.release()}",
        hostname=platform.node(),
        cpu=cpu,
        gpus=gpus,
        ram=ram,
        motherboard=motherboard,
        storage=storage,
        displays=displays,
    )


def _probe_macos() -> SystemProfile:
    cpu_name = _run_cmd(["sysctl", "-n", "machdep.cpu.brand_string"]) or "Apple Silicon"
    log_threads = os.cpu_count() or 8
    phys_cores = int(_run_cmd(["sysctl", "-n", "hw.physicalcpu"]) or log_threads)
    socket, chipset = _infer_socket_and_chipset(cpu_name, "Apple")
    cpu = CPUInfo(
        name=cpu_name,
        vendor="Apple",
        physical_cores=phys_cores,
        logical_threads=log_threads,
        base_clock_mhz=3200,
        max_clock_mhz=3500,
        socket=socket,
    )
    mem_bytes = int(_run_cmd(["sysctl", "-n", "hw.memsize"]) or 0)
    total_ram = round(mem_bytes / (1024**3), 1) if mem_bytes > 0 else _fallback_total_ram_gb()
    ram = RAMInfo(total_gb=total_ram, stick_count=1, speed_mhz=6400, ddr_type="LPDDR5", channel_mode="Unified Memory")
    gpus = [GPUInfo(name=f"{cpu_name} Integrated GPU", vendor="Apple", vram_gb=round(total_ram * 0.7, 1), is_integrated=True)]
    disk_gb = round(shutil.disk_usage("/").total / (1000**3), 1)
    storage = [StorageDrive(name="Apple Fabric NVMe", capacity_gb=disk_gb, media_type="NVMe SSD", bus_type="NVME")]
    displays = [DisplayInfo(name="Built-in / Primary Display", width=2560, height=1600, refresh_hz=120)]
    return SystemProfile(
        os_name=f"macOS {platform.mac_ver()[0]}",
        hostname=platform.node(),
        cpu=cpu,
        gpus=gpus,
        ram=ram,
        motherboard=MotherboardInfo(manufacturer="Apple", model="Mac", chipset=chipset, socket=socket),
        storage=storage,
        displays=displays,
    )


def scan_local_hardware() -> SystemProfile:
    sys_name = platform.system().lower()
    if sys_name == "windows":
        return _probe_windows()
    if sys_name == "darwin":
        return _probe_macos()
    return _probe_linux()


def get_demo_profile() -> SystemProfile:
    """Realistic mid-range gaming PC profile with common upgrade opportunities."""
    return SystemProfile(
        os_name="Windows 11 Pro (Demo Profile)",
        hostname="GAMING-RIG-01",
        cpu=CPUInfo(
            name="AMD Ryzen 5 5600 6-Core Processor",
            vendor="AMD",
            physical_cores=6,
            logical_threads=12,
            base_clock_mhz=3500,
            max_clock_mhz=4400,
            socket="AM4",
            l3_cache_mb=32.0,
        ),
        gpus=[
            GPUInfo(
                name="NVIDIA GeForce RTX 3060",
                vendor="NVIDIA",
                vram_gb=8.0,
                driver_version="566.14",
                is_integrated=False,
            )
        ],
        ram=RAMInfo(
            total_gb=16.0,
            stick_count=2,
            speed_mhz=2400,
            ddr_type="DDR4",
            channel_mode="Dual-Channel (2 sticks)",
            sticks=[
                RAMStick(slot="DIMM_A2", capacity_gb=8.0, speed_mhz=2400, manufacturer="Corsair", ddr_type="DDR4"),
                RAMStick(slot="DIMM_B2", capacity_gb=8.0, speed_mhz=2400, manufacturer="Corsair", ddr_type="DDR4"),
            ],
        ),
        motherboard=MotherboardInfo(
            manufacturer="Gigabyte Technology Co., Ltd.",
            model="B450 AORUS ELITE V2",
            chipset="B450",
            socket="AM4",
            bios_version="F62",
        ),
        storage=[
            StorageDrive(name="Kingston NV2 500GB", capacity_gb=500.0, media_type="NVMe SSD", bus_type="NVME"),
            StorageDrive(name="Seagate Barracuda 2TB", capacity_gb=2000.0, media_type="HDD (Mechanical)", bus_type="SATA"),
        ],
        displays=[
            DisplayInfo(name="LG UltraGear 24GN60R", width=1920, height=1080, refresh_hz=144),
        ],
    )
