# 🎮 ghostrig

[Versione in italiano](README.it.md)

Preview the gaming score, bottleneck, and hardware table from the built-in sample rig.

![Ghostrig demo showing a gaming score of 58 out of 100, a GPU bottleneck, and a table of detected hardware](docs/demo-preview.png)


## ⚡ Quick Start (Beginner-Friendly Guide)

No prior experience with GitHub or the Windows terminal is required. Choose **Method A** (1-click graphical launcher) or **Method B** (copy-paste terminal commands).

---

### Method A: 1-Click Launch (No Terminal Commands Required)

#### Step 1: Install Python (One-Time Setup)
**ghostrig** requires Python to run. If you already have Python installed, skip to **Step 2**.
1. Open **[python.org/downloads](https://www.python.org/downloads/)** and click the yellow **Download Python** button.
2. Open the downloaded installer file.
3. **IMPORTANT:** Before clicking *Install Now*, check the box at the bottom labeled **"Add python.exe to PATH"**.
4. Click **Install Now** and wait until the setup finishes.

#### Step 2: Download and Unblock ghostrig from GitHub
1. Scroll to the top of this GitHub page, click the green **`<> Code`** button, and click **Download ZIP**.
2. Open your **Downloads** folder and locate `ghostrig-main.zip`.
3. **Prevent the Windows security block:** Right-click `ghostrig-main.zip` → click **Properties** → check the **Unblock** box at the bottom → click **OK**.
4. Right-click `ghostrig-main.zip` again → click **Extract All...** → click **Extract**.

#### Step 3: Run the Program
1. Open the extracted **`ghostrig-main`** folder and double-click **`Avvia_Ghostrig.bat`**.
   * *Note:* If Windows shows a blue *"Windows protected your PC"* popup, click **More info** → **Run anyway**.
2. **First launch only:** Wait 10–15 seconds while the script automatically prepares the environment.
3. Once the menu appears, press a number key on your keyboard to start the hardware analysis:
   * **`1`** — **1080p** (Full HD Gaming)
   * **`2`** — **1440p** (QHD Gaming — Default)
   * **`3`** — **4K** (2160p Ultra / GPU-Heavy)
   * **`4`** — **Competitive** (High FPS / eSports)

---

### Method B: Step-by-Step PowerShell / Terminal Guide

If you prefer running **ghostrig** directly from the Windows terminal without downloading a ZIP file:

1. **Ensure Python and Git are installed:**
   * Download **[Python 3.10+](https://www.python.org/downloads/)** (check **"Add python.exe to PATH"** during setup).
   * Download **[Git for Windows](https://git-scm.com/download/win)** and install it with default options.
2. **Open PowerShell:** Press **`Win + X`** on your keyboard and click **Terminal** or **PowerShell**.
3. **Install ghostrig directly from GitHub** (copy and paste this exact command, then press **Enter**):
   ```powershell
   pip install git+https://github.com/matteomarra99/ghostrig.git
   ```
4. **Run the hardware & bottleneck scan** using `python -m ghostrig.cli`:
   * **Default profile (1440p):**
     ```powershell
     python -m ghostrig.cli
     ```
   * **4K Ultra profile (2160p):**
     ```powershell
     python -m ghostrig.cli --target-res 4k
     ```
   * **1080p Full HD profile:**
     ```powershell
     python -m ghostrig.cli --target-res 1080p
     ```
   * **Competitive / eSports high-FPS profile:**
     ```powershell
     python -m ghostrig.cli --target-res competitive
     ```
   * **Export full hardware report as JSON:**
     ```powershell
     python -m ghostrig.cli --target-res 4k --json
     ```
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



