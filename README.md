# 🎮 ghostrig

## ⚡ Quick Start (Step-by-Step Guide for Beginners)

No coding or terminal experience is required. Follow these steps to download and run **ghostrig** on your Windows PC:

### Step 1: Install Python (One-Time Setup)
**ghostrig** runs on Python. If you already have Python installed, skip to **Step 2**.
1. Go to **[python.org/downloads](https://www.python.org/downloads/)** and click the yellow **Download Python** button.
2. Open the downloaded installer.
3. **IMPORTANT:** Before clicking *Install Now*, check the box at the bottom that says **"Add python.exe to PATH"**.
4. Click **Install Now** and wait for the setup to finish.

---

### Step 2: Download ghostrig from GitHub
1. Scroll to the top of this page, click the green **`<> Code`** button, and select **Download ZIP**.
2. Open your **Downloads** folder and find `ghostrig-main.zip`.
3. **Prevent the Windows security warning:** Right-click `ghostrig-main.zip` → click **Properties** → check the **Unblock** box at the bottom → click **OK**.
4. Right-click `ghostrig-main.zip` again → click **Extract All...** → click **Extract**.

---

### Step 3: Launch the Program
1. Open the extracted **`ghostrig-main`** folder.
2. Double-click **`Avvia_Ghostrig.bat`**.
   * *Note:* If Windows still shows a blue *"Windows protected your PC"* popup, click **More info** → **Run anyway** (this appears only because free open-source scripts do not carry a paid commercial certificate).
3. **First launch only:** A terminal window will open and automatically set up everything needed (takes about 10–15 seconds). Wait until the menu appears.
4. Press a number key on your keyboard to analyze your PC:
   * **`1`** — **1080p** (Full HD Gaming)
   * **`2`** — **1440p** (QHD Gaming — Default)
   * **`3`** — **4K** (2160p Ultra / GPU-Heavy)
   * **`4`** — **Competitive** (High FPS / eSports)

---

### Alternative: Command-Line Install (For Advanced Users)
If you already use Python and Git from the terminal, install and run **ghostrig** directly with:
```powershell
pip install git+[https://github.com/matteomarra99/ghostrig.git](https://github.com/matteomarra99/ghostrig.git)
ghostrig --target-res 1440p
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


