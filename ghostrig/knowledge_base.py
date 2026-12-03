from __future__ import annotations

import re

from .models import (
    AuditReport,
    CPUInfo,
    GPUInfo,
    Priority,
    SystemProfile,
    UpgradeRecommendation,
)


def score_cpu(cpu: CPUInfo) -> int:
    name = cpu.name.upper()
    score = 45

    if "X3D" in name:
        score = 92
        if "9800X3D" in name or "9950X3D" in name:
            score = 99
        elif "7800X3D" in name or "7950X3D" in name:
            score = 96
        elif "5800X3D" in name or "5700X3D" in name:
            score = 86
        return score

    m_ryzen = re.search(r"RYZEN\s+([3579])\s+(\d{4})", name)
    if m_ryzen:
        tier = int(m_ryzen.group(1))
        model = int(m_ryzen.group(2))
        gen = model // 1000
        base_map = {1: 32, 2: 38, 3: 48, 4: 46, 5: 62, 7: 78, 8: 72, 9: 84}
        score = base_map.get(gen, 55) + (tier - 5) * 4
        return max(20, min(95, score))

    if "ULTRA 9" in name:
        return 86
    if "ULTRA 7" in name:
        return 82
    if "ULTRA 5" in name:
        return 75

    m_intel = re.search(r"I([3579])-(\d{4,5})", name)
    if m_intel:
        tier = int(m_intel.group(1))
        num = int(m_intel.group(2))
        gen = num // 1000
        if gen >= 14:
            score = 78 + (tier - 5) * 5
        elif gen == 13:
            score = 76 + (tier - 5) * 5
        elif gen == 12:
            score = 70 + (tier - 5) * 4
        elif gen in (10, 11):
            score = 54 + (tier - 5) * 4
        elif gen in (8, 9):
            score = 42 + (tier - 5) * 4
        else:
            score = 30
        return max(18, min(94, score))

    if "APPLE M" in name:
        if "MAX" in name or "ULTRA" in name:
            return 84
        if "PRO" in name:
            return 76
        return 66

    score = 30 + min(cpu.physical_cores * 4, 40)
    return max(20, min(85, score))


def score_gpu(gpu: GPUInfo) -> int:
    if gpu.is_integrated:
        return 18

    name = gpu.name.upper()
    tier_rules: list[tuple[str, int]] = [
        (r"RTX\s*5090", 100),
        (r"RTX\s*4090", 97),
        (r"RTX\s*5080", 94),
        (r"RTX\s*4080", 90),
        (r"RX\s*7900\s*XTX", 90),
        (r"RTX\s*5070\s*TI", 88),
        (r"RTX\s*4070\s*TI\s*SUPER", 86),
        (r"RX\s*7900\s*XT", 85),
        (r"RX\s*9070\s*XT", 86),
        (r"RTX\s*4070\s*TI", 82),
        (r"RTX\s*5070", 82),
        (r"RTX\s*4070\s*SUPER", 80),
        (r"RX\s*7900\s*GRE", 79),
        (r"RX\s*7800\s*XT", 77),
        (r"RTX\s*3080\s*TI|RTX\s*3090", 81),
        (r"RTX\s*4070", 75),
        (r"RX\s*6800\s*XT|RX\s*6900|RX\s*6950", 76),
        (r"RTX\s*3080", 75),
        (r"RX\s*7700\s*XT", 71),
        (r"RTX\s*3070\s*TI|RTX\s*3070", 67),
        (r"RX\s*6750\s*XT|RX\s*6700\s*XT", 65),
        (r"RTX\s*4060\s*TI", 65),
        (r"RTX\s*3060\s*TI", 63),
        (r"ARC\s*B580", 61),
        (r"RTX\s*4060", 58),
        (r"RX\s*7600", 56),
        (r"RX\s*6650\s*XT|RX\s*6600\s*XT", 55),
        (r"RTX\s*3060", 53 if gpu.vram_gb >= 12 else 49),
        (r"RX\s*6600", 49),
        (r"ARC\s*A770|ARC\s*A750", 52),
        (r"RTX\s*2080", 62),
        (r"RTX\s*2070", 54),
        (r"RTX\s*2060", 46),
        (r"RTX\s*3050", 38),
        (r"GTX\s*1660", 36),
        (r"GTX\s*1080", 45),
        (r"GTX\s*1070", 38),
        (r"GTX\s*1650|GTX\s*1060|GTX\s*1050", 28),
    ]
    for pattern, val in tier_rules:
        if re.search(pattern, name):
            return val

    if gpu.vram_gb >= 16:
        return 75
    if gpu.vram_gb >= 12:
        return 62
    if gpu.vram_gb >= 8:
        return 48
    if gpu.vram_gb >= 6:
        return 35
    return 24


def _pick_primary_gpu(gpus: list[GPUInfo]) -> GPUInfo:
    discrete = [g for g in gpus if not g.is_integrated]
    pool = discrete if discrete else gpus
    return max(pool, key=lambda g: (score_gpu(g), g.vram_gb))


def analyze_system_for_gaming(
    profile: SystemProfile,
    target_res: str = "1440p",
    budget_mode: str = "value",
) -> AuditReport:
    recs: list[UpgradeRecommendation] = []
    res = target_res.lower()
    no_limit = budget_mode.lower() == "no-limit"

    cpu = profile.cpu
    gpu = _pick_primary_gpu(profile.gpus)
    ram = profile.ram
    board = profile.motherboard
    primary_display = max(profile.displays, key=lambda d: (d.refresh_hz, d.width * d.height))

    cpu.tier_score = score_cpu(cpu)
    gpu.tier_score = score_gpu(gpu)

    # 1. RAM Analysis
    if ram.ddr_type == "DDR4" and 0 < ram.speed_mhz <= 2666:
        recs.append(
            UpgradeRecommendation(
                priority=Priority.FREE_TWEAK,
                component="RAM (BIOS Profile)",
                current_status=f"{ram.total_gb:.0f} GB DDR4 running at {ram.speed_mhz} MT/s",
                bottleneck_reason="XMP/DOCP is disabled in BIOS; memory is locked at base JEDEC speed, hurting 1% low FPS.",
                recommended_upgrade="Reboot into BIOS/UEFI and enable XMP / DOCP Profile 1 (zero cost).",
                expected_impact="+5% to +12% smoother 1% low frametimes in CPU-bound games (FREE).",
            )
        )
    elif ram.ddr_type == "DDR5" and 0 < ram.speed_mhz <= 4800:
        recs.append(
            UpgradeRecommendation(
                priority=Priority.FREE_TWEAK,
                component="RAM (BIOS Profile)",
                current_status=f"{ram.total_gb:.0f} GB DDR5 running at {ram.speed_mhz} MT/s",
                bottleneck_reason="EXPO/XMP is disabled; DDR5 is running at stock 4800 MT/s.",
                recommended_upgrade="Enable EXPO / XMP in BIOS to unlock rated 5600-6000+ MT/s speeds.",
                expected_impact="+6% to +14% higher minimum FPS in modern Unreal Engine 5 titles (FREE).",
            )
        )

    if ram.total_gb < 16:
        recs.append(
            UpgradeRecommendation(
                priority=Priority.CRITICAL,
                component="System RAM",
                current_status=f"{ram.total_gb:.0f} GB ({ram.channel_mode})",
                bottleneck_reason="Under 16 GB causes severe stuttering, asset-streaming hitches, and OS pagefile thrashing.",
                recommended_upgrade=f"Upgrade to a matched 2x16 GB (32 GB) {ram.ddr_type} dual-channel kit.",
                expected_impact="Eliminates memory-induced micro-stutters across all modern games.",
            )
        )
    elif ram.stick_count == 1:
        recs.append(
            UpgradeRecommendation(
                priority=Priority.HIGH,
                component="System RAM",
                current_status=f"{ram.total_gb:.0f} GB Single-Channel (1 stick)",
                bottleneck_reason="Single-channel memory cuts memory bandwidth in half, starving the CPU during gaming.",
                recommended_upgrade=f"Add an identical second {ram.total_gb:.0f} GB {ram.ddr_type} module for Dual-Channel.",
                expected_impact="+15% to +25% FPS uplift in CPU-heavy shooters and open-world games.",
            )
        )
    elif ram.total_gb <= 16:
        recs.append(
            UpgradeRecommendation(
                priority=Priority.MEDIUM,
                component="System RAM",
                current_status=f"16 GB {ram.ddr_type} ({ram.channel_mode})",
                bottleneck_reason="16 GB hits 90-98% usage in modern titles (Warzone, Tarkov, Starfield) with Discord/browser open.",
                recommended_upgrade=f"Upgrade to 32 GB (2x16 GB) {ram.ddr_type}-{'3600 CL16' if ram.ddr_type == 'DDR4' else '6000 CL30'}.",
                expected_impact="Eliminates background stutter and improves 0.1% frametime consistency.",
            )
        )
    else:
        recs.append(
            UpgradeRecommendation(
                priority=Priority.OPTIMAL,
                component="System RAM",
                current_status=f"{ram.total_gb:.0f} GB {ram.ddr_type} ({ram.channel_mode})",
                bottleneck_reason="Capacity and channel configuration meet or exceed modern gaming requirements.",
                recommended_upgrade="No RAM hardware upgrade needed.",
                expected_impact="Already optimal for gaming and multitasking.",
            )
        )

    # 2. GPU Analysis
    target_gpu_score = {"1080p": 62, "competitive": 65, "1440p": 77, "4k": 90}.get(res, 75)
    min_vram = {"1080p": 8.0, "competitive": 8.0, "1440p": 12.0, "4k": 16.0}.get(res, 12.0)

    if gpu.is_integrated:
        rec_gpu = "NVIDIA RTX 4060 / AMD RX 7600 (1080p) or RX 7800 XT / RTX 4070 Super (1440p)"
        recs.append(
            UpgradeRecommendation(
                priority=Priority.CRITICAL,
                component="Graphics Card (GPU)",
                current_status=f"{gpu.name} (Integrated Graphics)",
                bottleneck_reason="Integrated graphics lack dedicated VRAM and shader throughput for modern 3D gaming.",
                recommended_upgrade=f"Install a dedicated PCIe GPU: {rec_gpu}.",
                expected_impact="+300% to +500% FPS increase; unlocks modern AAA gaming.",
            )
        )
    elif gpu.tier_score < target_gpu_score or gpu.vram_gb < min_vram:
        vram_note = (
            f"Only {gpu.vram_gb:.0f} GB VRAM causes texture pop-in or frame drops at {res.upper()}."
            if 0 < gpu.vram_gb < min_vram
            else f"Compute tier ({gpu.tier_score}/100) limits sustained high-refresh FPS at {res.upper()}."
        )
        if res in ("1080p", "competitive"):
            suggestion = (
                "AMD RX 7700 XT (12GB) or NVIDIA RTX 4070 Super (12GB)"
                if no_limit
                else "AMD RX 7600 XT (16GB) / Intel Arc B580 (12GB) / RTX 4060 Ti"
            )
        elif res == "1440p":
            suggestion = (
                "NVIDIA RTX 4070 Ti Super (16GB) / RTX 5070 Ti or AMD RX 7900 XT (20GB)"
                if no_limit
                else "AMD RX 7800 XT (16GB) or NVIDIA RTX 4070 Super (12GB)"
            )
        else:
            suggestion = (
                "NVIDIA RTX 4090 / RTX 5080 (16GB+)"
                if no_limit
                else "AMD RX 7900 XTX (24GB) or NVIDIA RTX 4070 Ti Super (16GB)"
            )

        prio = Priority.CRITICAL if (gpu.tier_score + 18 < target_gpu_score or (0 < gpu.vram_gb <= 6)) else Priority.HIGH
        recs.append(
            UpgradeRecommendation(
                priority=prio,
                component="Graphics Card (GPU)",
                current_status=f"{gpu.name} ({gpu.vram_gb:.0f} GB VRAM)",
                bottleneck_reason=vram_note,
                recommended_upgrade=f"Upgrade GPU to {suggestion}.",
                expected_impact=f"+45% to +95% average FPS at {res.upper()} with High/Ultra textures.",
            )
        )
    else:
        recs.append(
            UpgradeRecommendation(
                priority=Priority.OPTIMAL,
                component="Graphics Card (GPU)",
                current_status=f"{gpu.name} ({gpu.vram_gb:.0f} GB VRAM)",
                bottleneck_reason=f"Well matched for {res.upper()} gaming.",
                recommended_upgrade="Keep current GPU; focus budget on CPU/display if bottlenecked elsewhere.",
                expected_impact="Strong native raster & upscaling headroom.",
            )
        )

    # 3. CPU + Motherboard Socket-Aware Analysis
    target_cpu_score = {"1080p": 72, "competitive": 85, "1440p": 74, "4k": 70}.get(res, 74)
    cpu_bottlenecked = (
        cpu.tier_score < target_cpu_score
        or (gpu.tier_score - cpu.tier_score >= 15)
        or (res == "competitive" and "X3D" not in cpu.name.upper() and cpu.tier_score < 86)
    )

    if cpu_bottlenecked:
        sock = board.socket
        if sock == "AM4":
            drop_in = "AMD Ryzen 7 5700X3D (best value) or Ryzen 7 5800X3D"
            note = f"Drop-in AM4 upgrade on your {board.model} (update BIOS first) - no new motherboard or RAM needed."
        elif sock == "AM5":
            drop_in = "AMD Ryzen 7 9800X3D" if no_limit else "AMD Ryzen 7 7800X3D (or Ryzen 5 7600X3D)"
            note = f"Direct drop-in AM5 upgrade on your {board.chipset} board; 3D V-Cache dominates gaming frametimes."
        elif sock == "LGA1700":
            drop_in = "Intel Core i7-14700K (no-limit) or Core i5-14600K / i5-13600K (value)"
            note = f"Drop-in LGA1700 upgrade on your {board.model} (ensure latest BIOS microcode 0x12B+ is installed)."
        elif sock == "LGA1851":
            drop_in = "Intel Core Ultra 7 265K"
            note = "Drop-in LGA1851 upgrade with improved memory latency tuning."
        else:
            drop_in = "Platform swap to AM5: AMD Ryzen 7 7800X3D + B650/B850 Motherboard + 32GB DDR5-6000"
            note = f"Current socket ({sock}) lacks modern high-IPC gaming CPUs; platform upgrade unlocks massive gains."

        prio = Priority.HIGH if (res == "competitive" or gpu.tier_score - cpu.tier_score >= 15 or cpu.tier_score < 60) else Priority.MEDIUM
        recs.append(
            UpgradeRecommendation(
                priority=prio,
                component=f"CPU ({sock})",
                current_status=f"{cpu.name} ({cpu.physical_cores}C/{cpu.logical_threads}T)",
                bottleneck_reason=(
                    f"CPU limits frame pacing in {'240Hz+ esports titles' if res == 'competitive' else 'CPU-bound scenes'} "
                    f"and holds back higher-tier GPUs."
                ),
                recommended_upgrade=f"{drop_in}. {note}",
                expected_impact="+20% to +45% higher 1% low FPS and sharper frame pacing.",
            )
        )
    else:
        recs.append(
            UpgradeRecommendation(
                priority=Priority.OPTIMAL,
                component=f"CPU ({board.socket})",
                current_status=f"{cpu.name} ({cpu.physical_cores}C/{cpu.logical_threads}T)",
                bottleneck_reason="Strong single-core IPC and cache performance for your target profile.",
                recommended_upgrade="No CPU upgrade required.",
                expected_impact="Zero CPU bottleneck in modern titles.",
            )
        )

    # 4. Storage Analysis
    has_nvme = any("NVME" in d.media_type.upper() for d in profile.storage)
    has_only_hdd = all("HDD" in d.media_type.upper() for d in profile.storage)
    small_nvme = has_nvme and sum(d.capacity_gb for d in profile.storage if "NVME" in d.media_type.upper()) <= 512

    if has_only_hdd:
        recs.append(
            UpgradeRecommendation(
                priority=Priority.CRITICAL,
                component="Storage",
                current_status="Mechanical HDD only",
                bottleneck_reason="Modern games (DirectStorage / UE5) stutter severely and take minutes to load on HDDs.",
                recommended_upgrade="Install a 1TB or 2TB PCIe Gen4 NVMe M.2 SSD (WD Black SN850X / Samsung 990 Pro / Kingston KC3000).",
                expected_impact="5x-10x faster loading screens and eliminates open-world texture streaming stutter.",
            )
        )
    elif not has_nvme or small_nvme:
        recs.append(
            UpgradeRecommendation(
                priority=Priority.MEDIUM,
                component="Storage",
                current_status=(
                    "Small NVMe (<=512 GB) + secondary HDD" if small_nvme else "SATA SSD only (no NVMe)"
                ),
                bottleneck_reason="Modern AAA titles exceed 100-150 GB each; running games off a secondary HDD cripples asset streaming.",
                recommended_upgrade="Add a dedicated 1TB-2TB PCIe Gen4 NVMe M.2 SSD for your Steam/game library.",
                expected_impact="Instant level transitions and zero asset-streaming hitches.",
            )
        )
    else:
        recs.append(
            UpgradeRecommendation(
                priority=Priority.OPTIMAL,
                component="Storage",
                current_status=f"{len(profile.storage)} drive(s) with NVMe SSD",
                bottleneck_reason="Fast solid-state bandwidth ready for DirectStorage games.",
                recommended_upgrade="No storage upgrade needed.",
                expected_impact="Optimal loading and streaming speeds.",
            )
        )

    # 5. Monitor / Display Bottleneck Check
    if primary_display.refresh_hz <= 75 and (gpu.tier_score >= 48 or res == "competitive"):
        recs.append(
            UpgradeRecommendation(
                priority=Priority.HIGH,
                component="Gaming Monitor",
                current_status=f"{primary_display.width}x{primary_display.height} @ {primary_display.refresh_hz}Hz",
                bottleneck_reason=f"Your monitor physically caps visible output at {primary_display.refresh_hz} FPS, wasting your GPU's extra frames.",
                recommended_upgrade=(
                    "Upgrade to a 24-inch 1080p 240Hz+ IPS/OLED monitor (esports) or 27-inch 1440p 165Hz-240Hz Fast IPS."
                ),
                expected_impact="Dramatically lower input latency and 2x-3x smoother motion clarity.",
            )
        )
    elif primary_display.width <= 1920 and gpu.tier_score >= 75 and res != "competitive":
        recs.append(
            UpgradeRecommendation(
                priority=Priority.MEDIUM,
                component="Gaming Monitor",
                current_status=f"{primary_display.width}x{primary_display.height} @ {primary_display.refresh_hz}Hz",
                bottleneck_reason="Your GPU has ample horsepower for 1440p high-refresh gaming but is underutilized at 1080p.",
                recommended_upgrade="Step up to a 27-inch 2560x1440 (QHD) 165Hz-240Hz IPS or OLED display.",
                expected_impact="78% sharper pixel density while maintaining high frame rates.",
            )
        )

    recs.sort(key=lambda r: -int(r.priority))

    ram_score = 35 if ram.total_gb < 16 else (65 if ram.stick_count == 1 or ram.total_gb <= 16 else 92)
    storage_score = 30 if has_only_hdd else (72 if small_nvme or not has_nvme else 95)
    weighted = (gpu.tier_score * 0.45) + (cpu.tier_score * 0.30) + (ram_score * 0.15) + (storage_score * 0.10)
    gaming_score = max(10, min(99, round(weighted)))

    actionable = [r for r in recs if r.priority >= Priority.MEDIUM]
    primary_bottleneck = actionable[0].component if actionable else "None (Balanced Gaming Rig)"

    return AuditReport(
        target_resolution=res.upper(),
        budget_mode=budget_mode.lower(),
        gaming_score=gaming_score,
        primary_bottleneck=primary_bottleneck,
        profile=profile,
        recommendations=recs,
    )
