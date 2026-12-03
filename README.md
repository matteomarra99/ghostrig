# 🎮 ghostrig

## ⚡ Quick Start (Windows — 1-Click Launch)

1. Click the green **`<> Code`** button above and select **Download ZIP**, then extract the archive.
2. Ensure **[Python 3.10+](https://www.python.org/downloads/)** is installed on your PC *(check **"Add Python to PATH"** during installation)*.
3. Double-click **`Avvia_Ghostrig.bat`**.
   * On the first run, it automatically creates an isolated environment and installs dependencies.
   * On every subsequent launch, it opens the hardware and bottleneck report immediately.

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Cross-Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-blueviolet.svg)](#)

**Deep local PC hardware scanner, gaming bottleneck detector, and component-by-component upgrade advisor.**

Thinking about upgrading your gaming rig but unsure whether to replace your GPU, drop in an X3D CPU on your current motherboard, or fix a hidden RAM speed bottleneck first? `ghostrig` interrogates your exact hardware telemetry locally and generates a prioritized, socket-aware upgrade roadmap tailored to your target resolution (`1080p`, `1440p`, `4K`, or `competitive` high-FPS)—**100% offline, zero telemetry.**

---

## ✨ Key Features

- **Deep Native Hardware Telemetry:** Queries Windows CIM + 64-bit Registry/NVML (bypassing the classic 4 GB WMI VRAM cap), Linux `sysfs`/`lspci`/`lsblk`, and macOS `system_profiler` to identify exact CPU models, GPU VRAM, individual RAM sticks, motherboard chipset, BIOS version, NVMe/SATA drives, and monitor refresh rate.
- **Socket & Platform-Aware CPU Upgrades:** Automatically detects your motherboard socket (`AM4`, `AM5`, `LGA1700`, `LGA1851`, `LGA1200`) and recommends the strongest drop-in gaming CPU without forcing an unnecessary motherboard swap (e.g., `Ryzen 7 5700X3D` on B450/B550 or `Ryzen 7 9800X3D` on AM5).
- **Free BIOS & Configuration Tweaks First:** Catches DDR4/DDR5 sticks stuck at base JEDEC clocks (`2133/2400/4800 MT/s` with XMP/EXPO disabled), single-channel RAM layouts, and monitor refresh-rate caps before you spend a single euro.
- **Resolution & Tier Matching:** Tailors GPU VRAM and compute advice to your goal (`competitive` 240Hz+ esports, `1080p` Ultra, `1440p` High-Refresh, or `4K`).
- **Automation & Sharing Ready:** Includes `--json` export and a built-in `--demo` mode to preview sample hardware audits anywhere.

---

## 🚀 Quickstart

### Install locally
```bash
git clone https://github.com/matteomarra99/ghostrig.git
cd ghostrig
pip install .
```

### Audit your PC hardware & get gaming upgrade recommendations
```bash
ghostrig
```

### Optimize for a specific gaming target & budget tier
```bash
ghostrig --target-res 1440p --budget value
ghostrig --target-res competitive --budget no-limit
```

### Export full hardware telemetry & upgrade report as JSON
```bash
ghostrig --json > my_rig_audit.json
```

---

## 🛠️ CLI Options

| Flag | Description |
| :--- | :--- |
| `--target-res` | Target gaming profile: `1080p`, `1440p`, `4k`, or `competitive` (default: `1440p`) |
| `--budget` | Upgrade budget strategy: `value` (best FPS/$) or `no-limit` (max performance) |
| `--json` | Output complete hardware inventory and recommendations in JSON |
| `--demo` | Run with a realistic sample gaming rig profile (great for testing in VMs/CI) |

---

## 🔒 Privacy Guarantee

`ghostrig` runs **100% locally** on your machine and makes zero network requests.

## 📄 License

MIT

