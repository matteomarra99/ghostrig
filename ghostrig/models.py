from __future__ import annotations

from dataclasses import dataclass, field, asdict
from enum import IntEnum


class Priority(IntEnum):
    OPTIMAL = 1
    FREE_TWEAK = 2
    MEDIUM = 3
    HIGH = 4
    CRITICAL = 5

    @property
    def label(self) -> str:
        return {
            Priority.OPTIMAL: "OPTIMAL",
            Priority.FREE_TWEAK: "FREE TWEAK",
            Priority.MEDIUM: "MEDIUM",
            Priority.HIGH: "HIGH",
            Priority.CRITICAL: "CRITICAL",
        }[self]


@dataclass
class CPUInfo:
    name: str
    vendor: str
    physical_cores: int
    logical_threads: int
    base_clock_mhz: int
    max_clock_mhz: int
    socket: str = "Unknown"
    l3_cache_mb: float = 0.0
    tier_score: int = 50


@dataclass
class GPUInfo:
    name: str
    vendor: str
    vram_gb: float
    driver_version: str = "Unknown"
    tier_score: int = 50
    is_integrated: bool = False


@dataclass
class RAMStick:
    slot: str
    capacity_gb: float
    speed_mhz: int
    manufacturer: str = "Unknown"
    ddr_type: str = "DDR4"


@dataclass
class RAMInfo:
    total_gb: float
    stick_count: int
    speed_mhz: int
    ddr_type: str
    channel_mode: str
    sticks: list[RAMStick] = field(default_factory=list)
    tier_score: int = 50


@dataclass
class MotherboardInfo:
    manufacturer: str
    model: str
    chipset: str
    socket: str
    bios_version: str = "Unknown"


@dataclass
class StorageDrive:
    name: str
    capacity_gb: float
    media_type: str  # NVMe SSD, SATA SSD, HDD
    bus_type: str


@dataclass
class DisplayInfo:
    name: str
    width: int
    height: int
    refresh_hz: int


@dataclass
class SystemProfile:
    os_name: str
    hostname: str
    cpu: CPUInfo
    gpus: list[GPUInfo]
    ram: RAMInfo
    motherboard: MotherboardInfo
    storage: list[StorageDrive]
    displays: list[DisplayInfo]


@dataclass
class UpgradeRecommendation:
    priority: Priority
    component: str
    current_status: str
    bottleneck_reason: str
    recommended_upgrade: str
    expected_impact: str

    def to_dict(self) -> dict:
        data = asdict(self)
        data["priority"] = self.priority.label
        return data


@dataclass
class AuditReport:
    target_resolution: str
    budget_mode: str
    gaming_score: int
    primary_bottleneck: str
    profile: SystemProfile
    recommendations: list[UpgradeRecommendation]

    def to_dict(self) -> dict:
        return {
            "tool": "ghostrig",
            "version": "0.1.0",
            "target_resolution": self.target_resolution,
            "budget_mode": self.budget_mode,
            "gaming_score": self.gaming_score,
            "primary_bottleneck": self.primary_bottleneck,
            "hardware": asdict(self.profile),
            "recommendations": [r.to_dict() for r in self.recommendations],
        }
