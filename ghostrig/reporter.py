from __future__ import annotations

import json
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from . import __version__
from .models import AuditReport, Priority

PRIORITY_STYLES = {
    Priority.CRITICAL: "bold white on red",
    Priority.HIGH: "bold red",
    Priority.MEDIUM: "bold yellow",
    Priority.FREE_TWEAK: "bold black on bright_green",
    Priority.OPTIMAL: "bold green",
}


def render_json_report(report: AuditReport) -> None:
    print(json.dumps(report.to_dict(), indent=2))


def render_terminal_report(report: AuditReport) -> None:
    console = Console()
    prof = report.profile

    score = report.gaming_score
    score_color = "bright_green" if score >= 80 else ("yellow" if score >= 55 else "red")
    filled = round(score / 5)
    bar = "█" * filled + "░" * (20 - filled)

    header = Text()
    header.append("🎮 GHOSTRIG ", style="bold cyan")
    header.append(f"v{__version__}", style="dim")
    header.append("  |  PC Hardware Telemetry & Gaming Upgrade Advisor\n", style="white")
    header.append("System: ", style="dim")
    header.append(f"{prof.hostname} ({prof.os_name})", style="bold white")
    header.append("  •  Target: ", style="dim")
    header.append(f"{report.target_resolution} ({report.budget_mode})", style="bold cyan")
    header.append("\nGaming Score: ", style="dim")
    header.append(f"[{bar}] {score}/100", style=f"bold {score_color}")
    header.append("  •  Primary Bottleneck: ", style="dim")
    header.append(f"{report.primary_bottleneck}", style="bold yellow")

    console.print(Panel(header, border_style="cyan", expand=False))

    hw_table = Table(
        title="Detected Hardware Telemetry",
        show_header=True,
        header_style="bold magenta",
        border_style="bright_black",
        expand=True,
    )
    hw_table.add_column("Component", width=16, style="bold white")
    hw_table.add_column("Detected Model", ratio=3)
    hw_table.add_column("Technical Specifications", ratio=3)

    hw_table.add_row(
        "CPU",
        f"[bold]{prof.cpu.name}[/bold]",
        f"{prof.cpu.physical_cores} Cores / {prof.cpu.logical_threads} Threads • Max {prof.cpu.max_clock_mhz} MHz • Socket {prof.cpu.socket}",
    )

    for idx, gpu in enumerate(prof.gpus):
        label = "GPU" if idx == 0 else f"GPU #{idx + 1}"
        vram_str = f"{gpu.vram_gb:.1f} GB VRAM" if gpu.vram_gb > 0 else "Shared/Unknown VRAM"
        hw_table.add_row(
            label,
            f"[bold]{gpu.name}[/bold]",
            f"{gpu.vendor} • {vram_str} • Driver {gpu.driver_version}",
        )

    ram_spd = f"{prof.ram.speed_mhz} MT/s" if prof.ram.speed_mhz > 0 else "Auto/Unknown MHz"
    hw_table.add_row(
        "RAM",
        f"[bold]{prof.ram.total_gb:.0f} GB {prof.ram.ddr_type}[/bold]",
        f"{prof.ram.channel_mode} • {ram_spd}",
    )

    hw_table.add_row(
        "Motherboard",
        f"[bold]{prof.motherboard.manufacturer} {prof.motherboard.model}[/bold]",
        f"Chipset {prof.motherboard.chipset} • Socket {prof.motherboard.socket} • BIOS {prof.motherboard.bios_version}",
    )

    storage_summary = " | ".join(
        f"{d.name} ({d.capacity_gb:.0f} GB {d.media_type})" for d in prof.storage
    )
    hw_table.add_row("Storage", f"[bold]{len(prof.storage)} Drive(s)[/bold]", storage_summary)

    disp_summary = " | ".join(
        f"{d.width}x{d.height} @ {d.refresh_hz}Hz" for d in prof.displays
    )
    hw_table.add_row("Display", f"[bold]{prof.displays[0].name}[/bold]", disp_summary)

    console.print(hw_table)

    up_table = Table(
        title=f"Gaming Upgrade Roadmap ({report.target_resolution} Target)",
        show_header=True,
        header_style="bold cyan",
        border_style="bright_black",
        expand=True,
    )
    up_table.add_column("Priority", width=13, justify="center")
    up_table.add_column("Component", width=18, style="bold")
    up_table.add_column("Diagnosis & Bottleneck", ratio=3)
    up_table.add_column("Recommended Action & FPS Gain", ratio=3)

    for rec in report.recommendations:
        badge = Text(f" {rec.priority.label} ", style=PRIORITY_STYLES[rec.priority])
        diag = f"[bold]{rec.current_status}[/bold]\n[dim]{rec.bottleneck_reason}[/dim]"
        action = f"[bold green]{rec.recommended_upgrade}[/bold green]\n[cyan]↳ Impact: {rec.expected_impact}[/cyan]"
        up_table.add_row(badge, rec.component, diag, action)

    console.print(up_table)
