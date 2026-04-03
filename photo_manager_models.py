from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
import re
import uuid

WEEKDAY_LABELS = ["周一", "周二", "周三", "周四", "周五", "周六", "周天"]
WEEKDAY_SHORT_LABELS = ["一", "二", "三", "四", "五", "六", "天"]
INVALID_FILE_CHARS = re.compile(r'[<>:"/\\|?*]')


def normalize_weekdays(weekdays: list[int]) -> list[int]:
    values = sorted({int(day) for day in weekdays if 0 <= int(day) <= 6})
    return values


def format_weekday_text(weekdays: list[int], compact: bool = False) -> str:
    values = normalize_weekdays(weekdays)
    if not values:
        return "未设置"
    if compact:
        return "周" + "".join(WEEKDAY_SHORT_LABELS[index] for index in values)
    return "、".join(WEEKDAY_LABELS[index] for index in values)



def format_month_day(target_date: date) -> str:
    return f"{target_date.month}.{target_date.day}"



def sanitize_filename(name: str, fallback: str = "未命名") -> str:
    cleaned = INVALID_FILE_CHARS.sub("_", name).strip().rstrip(".")
    return cleaned or fallback


@dataclass
class SchoolPreset:

    preset_id: str
    name: str
    weekdays: list[int]
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    @classmethod
    def create(cls, name: str, weekdays: list[int]) -> "SchoolPreset":
        return cls(
            preset_id=uuid.uuid4().hex,
            name=name.strip(),
            weekdays=normalize_weekdays(weekdays),
        )

    @classmethod
    def from_dict(cls, data: dict) -> "SchoolPreset":
        return cls(
            preset_id=str(data.get("preset_id") or uuid.uuid4().hex),
            name=str(data.get("name") or "").strip(),
            weekdays=normalize_weekdays(list(data.get("weekdays") or [])),
            created_at=str(data.get("created_at") or datetime.now().isoformat(timespec="seconds")),
            updated_at=str(data.get("updated_at") or datetime.now().isoformat(timespec="seconds")),
        )

    def to_dict(self) -> dict:
        return {
            "preset_id": self.preset_id,
            "name": self.name,
            "weekdays": normalize_weekdays(self.weekdays),
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    def touch(self) -> None:
        self.updated_at = datetime.now().isoformat(timespec="seconds")

    @property
    def display_name(self) -> str:
        return f"{self.name}-{self.weekday_badge}"

    @property
    def weekday_text(self) -> str:
        return format_weekday_text(self.weekdays, compact=False)

    @property
    def weekday_badge(self) -> str:
        return format_weekday_text(self.weekdays, compact=True)

    @property
    def file_name(self) -> str:
        return f"{sanitize_filename(self.name, self.preset_id)}_{self.preset_id[:8]}.json"


@dataclass
class SchoolPlan:

    preset: SchoolPreset
    dates: list[date]


@dataclass
class PhotoFileNode:

    label: str
    path: Path



@dataclass
class DateFolderNode:

    label: str
    path: Path
    file_count: int
    photos: list[PhotoFileNode]


@dataclass
class SchoolFolderNode:


    label: str
    path: Path
    dates: list[DateFolderNode]


@dataclass
class OwnerFolderNode:

    label: str
    path: Path
    schools: list[SchoolFolderNode]


@dataclass
class TemplateBundleNode:

    label: str
    path: Path
    owners: list[OwnerFolderNode]


__all__ = [
    "WEEKDAY_LABELS",
    "WEEKDAY_SHORT_LABELS",
    "SchoolPreset",
    "SchoolPlan",
    "PhotoFileNode",

    "DateFolderNode",
    "SchoolFolderNode",

    "OwnerFolderNode",
    "TemplateBundleNode",
    "normalize_weekdays",
    "format_weekday_text",
    "format_month_day",
    "sanitize_filename",
]
