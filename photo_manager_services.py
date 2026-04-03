from __future__ import annotations

from calendar import monthrange
from datetime import date
import json
from pathlib import Path
import re
import shutil
from typing import Iterable

try:
    from .photo_manager_models import (
        DateFolderNode,
        OwnerFolderNode,
        PhotoFileNode,
        SchoolFolderNode,
        SchoolPlan,
        SchoolPreset,
        TemplateBundleNode,
        format_month_day,
        sanitize_filename,
    )
except ImportError:
    from photo_manager_models import (
        DateFolderNode,
        OwnerFolderNode,
        PhotoFileNode,
        SchoolFolderNode,
        SchoolPlan,
        SchoolPreset,
        TemplateBundleNode,
        format_month_day,
        sanitize_filename,
    )

import zipfile
import sys
import os

def get_base_dir() -> Path:
    if getattr(sys, 'frozen', False):
        appdata = os.environ.get('APPDATA', os.path.expanduser('~'))
        base_dir = Path(appdata) / "PhotoManager"
    else:
        base_dir = Path(__file__).resolve().parent
    return base_dir

BASE_DIR = get_base_dir()
SCHOOLS_DIR = BASE_DIR / "schools"
TEMPLATES_DIR = BASE_DIR / "templates"
PACKAGES_DIR = BASE_DIR / "packages"
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".gif"}
BUNDLE_PERIOD_PATTERN = re.compile(r"-(?P<year>\d{4})-(?P<month>\d{1,2})$")
PHOTO_NAME_PATTERN = re.compile(r"^(?P<prefix>.+)\((?P<index>\d+)\)$")


def ensure_app_directories() -> None:
    SCHOOLS_DIR.mkdir(parents=True, exist_ok=True)
    TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)
    PACKAGES_DIR.mkdir(parents=True, exist_ok=True)


class SchoolPresetRepository:
    def __init__(self, directory: Path = SCHOOLS_DIR):
        self.directory = directory
        self.directory.mkdir(parents=True, exist_ok=True)

    def list_presets(self) -> list[SchoolPreset]:
        presets: list[SchoolPreset] = []
        for file_path in sorted(self.directory.glob("*.json")):
            try:
                data = json.loads(file_path.read_text(encoding="utf-8"))
                preset = SchoolPreset.from_dict(data)
            except (OSError, json.JSONDecodeError, TypeError, ValueError):
                continue
            if preset.name:
                presets.append(preset)
        presets.sort(key=lambda item: (item.name, item.weekdays))
        return presets

    def save(self, preset: SchoolPreset) -> Path:
        preset.touch()
        existing_path = self.find_path_by_id(preset.preset_id)
        target_path = existing_path or (self.directory / preset.file_name)
        target_path.write_text(
            json.dumps(preset.to_dict(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return target_path

    def delete(self, preset_id: str) -> bool:
        path = self.find_path_by_id(preset_id)
        if path is None or not path.exists():
            return False
        path.unlink()
        return True

    def find_path_by_id(self, preset_id: str) -> Path | None:
        for file_path in self.directory.glob("*.json"):
            try:
                data = json.loads(file_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            if str(data.get("preset_id")) == preset_id:
                return file_path
        return None


class TemplateService:
    def __init__(self, templates_dir: Path = TEMPLATES_DIR, packages_dir: Path = PACKAGES_DIR):
        self.templates_dir = templates_dir
        self.packages_dir = packages_dir
        self.templates_dir.mkdir(parents=True, exist_ok=True)
        self.packages_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def generate_class_dates(year: int, month: int, weekdays: Iterable[int]) -> list[date]:
        weekday_set = {int(day) for day in weekdays if 0 <= int(day) <= 6}
        total_days = monthrange(year, month)[1]
        dates = [date(year, month, day) for day in range(1, total_days + 1)]
        return [target_date for target_date in dates if target_date.weekday() in weekday_set]

    @staticmethod
    def bundle_name(owner_name: str, year: int, month: int) -> str:
        owner_folder = sanitize_filename(owner_name, "工作目录")
        return f"{owner_folder}-{year}-{month}"

    def create_template_bundle(
        self,
        owner_name: str,
        year: int,
        month: int,
        plans: list[SchoolPlan],
    ) -> Path:
        bundle_root = self.templates_dir / self.bundle_name(owner_name, year, month)
        if not plans:
            raise ValueError("至少需要选择一个学校")

        school_specs: list[tuple[SchoolPlan, Path, list[date]]] = []
        for plan in plans:
            school_folder = sanitize_filename(plan.preset.name, "学校")
            school_root = bundle_root / school_folder
            if school_root.exists():
                raise FileExistsError(f"{bundle_root.name} 下已存在 {plan.preset.name} 目录")

            unique_dates = sorted({target_date for target_date in plan.dates})
            if not unique_dates:
                raise ValueError(f"{plan.preset.name} 至少需要一个上课日期")
            school_specs.append((plan, school_root, unique_dates))

        for _, school_root, unique_dates in school_specs:
            school_root.mkdir(parents=True, exist_ok=True)
            for target_date in unique_dates:
                (school_root / format_month_day(target_date)).mkdir(exist_ok=True)
        return bundle_root

    def scan_bundles(self) -> list[TemplateBundleNode]:
        bundles: list[TemplateBundleNode] = []
        if not self.templates_dir.exists():
            return bundles

        for bundle_path in sorted((path for path in self.templates_dir.iterdir() if path.is_dir()), key=lambda item: item.name):
            school_nodes: list[SchoolFolderNode] = []
            for school_path in self._bundle_school_paths(bundle_path):
                date_nodes: list[DateFolderNode] = []
                for date_path in sorted((path for path in school_path.iterdir() if path.is_dir()), key=self._month_day_sort_key):
                    photo_nodes = [
                        PhotoFileNode(label=file_path.name, path=file_path)
                        for file_path in sorted(
                            (child for child in date_path.iterdir() if child.is_file() and child.suffix.lower() in IMAGE_SUFFIXES),
                            key=self._photo_sort_key,
                        )
                    ]
                    date_nodes.append(
                        DateFolderNode(
                            label=date_path.name,
                            path=date_path,
                            file_count=len(photo_nodes),
                            photos=photo_nodes,
                        )
                    )
                school_nodes.append(SchoolFolderNode(label=school_path.name, path=school_path, dates=date_nodes))

            try:
                owner_name = self.bundle_owner_name(bundle_path.name)
            except ValueError:
                owner_name = bundle_path.name
            owner_node = OwnerFolderNode(label=owner_name, path=bundle_path, schools=school_nodes)
            bundles.append(TemplateBundleNode(label=bundle_path.name, path=bundle_path, owners=[owner_node]))
        return bundles


    def add_school_directory(self, bundle_dir: Path, preset: SchoolPreset) -> Path:
        bundle_dir = Path(bundle_dir).resolve()
        relative_parts = self._resolve_templates_parts(bundle_dir)
        if len(relative_parts) != 1:
            raise ValueError("只能在姓名+年月目录下添加学校目录")

        year, month = self.bundle_period(bundle_dir)
        target_dates = self.generate_class_dates(year, month, preset.weekdays)
        if not target_dates:
            raise ValueError(f"{preset.name} 在 {year} 年 {month} 月没有可创建的上课日期")

        school_name = sanitize_filename(preset.name, "学校")
        if school_name in {path.name for path in self._bundle_school_paths(bundle_dir)}:
            raise FileExistsError(f"{bundle_dir.name} 下已存在 {preset.name} 目录")

        school_dir = bundle_dir / school_name
        school_dir.mkdir(parents=True, exist_ok=False)
        for target_date in target_dates:
            (school_dir / format_month_day(target_date)).mkdir(exist_ok=False)
        return school_dir

    def add_date_directory(self, school_dir: Path, target_date: date) -> Path:
        school_dir = Path(school_dir).resolve()
        relative_parts = self._resolve_templates_parts(school_dir)
        if len(relative_parts) not in {2, 3}:
            raise ValueError("只能在学校目录下添加日期文件夹")

        year, month = self.bundle_period(school_dir)
        if target_date.year != year or target_date.month != month:
            raise ValueError(f"新增日期必须属于 {year} 年 {month} 月")

        date_dir = school_dir / format_month_day(target_date)
        if date_dir.exists():
            raise FileExistsError(f"{school_dir.name} 下已存在 {date_dir.name} 目录")
        date_dir.mkdir(parents=False, exist_ok=False)
        return date_dir


    def upload_images(self, date_dir: Path, image_paths: Iterable[str]) -> list[Path]:
        date_dir.mkdir(parents=True, exist_ok=True)
        current_index = self._next_photo_index(date_dir)
        saved_files: list[Path] = []
        prefix = date_dir.name

        for image_path in image_paths:
            source = Path(image_path)
            if source.suffix.lower() not in IMAGE_SUFFIXES or not source.is_file():
                continue
            current_index += 1
            extension = source.suffix.lower() or ".jpg"
            target = date_dir / f"{prefix}({current_index}){extension}"
            shutil.copy2(source, target)
            saved_files.append(target)
        return saved_files

    def auto_rename_images(self, date_dir: Path) -> list[Path]:
        date_dir = Path(date_dir).resolve()
        if not date_dir.exists() or not date_dir.is_dir():
            raise FileNotFoundError(f"目录不存在：{date_dir}")

        image_files = sorted(
            (child for child in date_dir.iterdir() if child.is_file() and child.suffix.lower() in IMAGE_SUFFIXES),
            key=self._photo_sort_key,
        )
        if not image_files:
            return []

        temp_files: list[Path] = []
        for index, file_path in enumerate(image_files, start=1):
            extension = file_path.suffix.lower() or ".jpg"
            temp_path = date_dir / f"__photo_manager_tmp__{index}{extension}"
            while temp_path.exists():
                temp_path = date_dir / f"__photo_manager_tmp__{index}_{len(temp_files) + 1}{extension}"
            file_path.rename(temp_path)
            temp_files.append(temp_path)

        renamed_files: list[Path] = []
        for index, temp_path in enumerate(temp_files, start=1):
            target_path = date_dir / f"{date_dir.name}({index}){temp_path.suffix.lower() or '.jpg'}"
            temp_path.rename(target_path)
            renamed_files.append(target_path)
        return renamed_files

    def clear_date_directory(self, date_dir: Path) -> int:

        if not date_dir.exists():
            return 0
        removed_count = 0
        for child in date_dir.iterdir():
            if child.is_dir():
                shutil.rmtree(child)
                removed_count += 1
            else:
                child.unlink(missing_ok=True)
                removed_count += 1
        return removed_count

    # def create_owner_package(self, bundle_dir: Path) -> Path:
    #     # import zipfile
    #     bundle_dir = Path(bundle_dir).resolve()
    #     relative_parts = self._resolve_templates_parts(bundle_dir)
    #     if len(relative_parts) != 1 or not bundle_dir.exists() or not bundle_dir.is_dir():
    #         raise FileNotFoundError(f"目录不存在或不是顶层目录包：{bundle_dir}")

    #     owner_name = self.bundle_owner_name(bundle_dir.name)
    #     zip_path = self.packages_dir / f"{owner_name}.zip"

    #     # 覆盖已存在的压缩包
    #     if zip_path.exists():
    #         zip_path.unlink()

    #     # 获取真正的学校目录列表：排除掉可能存在的与 owner_name 同名的子目录
    #     school_dirs = []
    #     for item in bundle_dir.iterdir():
    #         if item.is_dir() and item.name != owner_name:
    #             school_dirs.append(item)

    #     # 如果没有找到学校目录，再尝试兼容旧结构（bundle_dir/owner_name/学校）
    #     if not school_dirs:
    #         legacy = bundle_dir / owner_name
    #         if legacy.exists() and legacy.is_dir():
    #             school_dirs = [d for d in legacy.iterdir() if d.is_dir()]

    #     if not school_dirs:
    #         raise ValueError(f"在 {bundle_dir} 下未找到任何学校目录")

    #     with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
    #         for school_dir in school_dirs:
    #             for file_path in school_dir.rglob('*'):
    #                 if file_path.is_file():
    #                     # 相对路径：学校目录下的子路径（如 "3.5/照片.jpg"）
    #                     rel = file_path.relative_to(school_dir)
    #                     # 压缩包内路径：姓名/学校名/相对路径
    #                     arcname = str(Path(owner_name) / school_dir.name / rel)
    #                     zf.write(file_path, arcname)

    #     return zip_path

    def create_owner_package(self, bundle_dir: Path) -> Path:
        # import zipfile
        bundle_dir = Path(bundle_dir).resolve()
        relative_parts = self._resolve_templates_parts(bundle_dir)
        if len(relative_parts) != 1 or not bundle_dir.exists() or not bundle_dir.is_dir():
            raise FileNotFoundError(f"目录不存在或不是顶层目录包：{bundle_dir}")

        owner_name = self.bundle_owner_name(bundle_dir.name)
        zip_path = self.packages_dir / f"{owner_name}.zip"
        

        # 覆盖已存在的压缩包
        if zip_path.exists():
            zip_path.unlink()

        # 第一步：获取所有可能的学校目录（排除任何与 owner_name 同名的目录）
        school_dirs = []
        # 如果存在 "bundle_dir/owner_name" 目录（旧版结构），则将其子目录视为学校
        legacy = bundle_dir / owner_name
        if legacy.exists() and legacy.is_dir():
            school_dirs = [d for d in legacy.iterdir() if d.is_dir()]
        else:
            # 否则，bundle_dir 下的直接子目录（排除与 owner_name 同名的）即为学校
            school_dirs = [d for d in bundle_dir.iterdir() if d.is_dir() and d.name != owner_name]

        if not school_dirs:
            raise ValueError(f"在 {bundle_dir} 下未找到任何学校目录")

        print(f"bundle_dir: {bundle_dir}")
        print(f"owner_name: {owner_name}")
        print(f"legacy exists: {(bundle_dir / owner_name).exists()}")
        print(f"school_dirs: {[d.name for d in school_dirs]}")

        # 第二步：打包，内部结构为：姓名/学校名/...
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            for school_dir in school_dirs:
                for file_path in school_dir.rglob('*'):
                    if file_path.is_file():
                        # 相对于学校目录的路径（例如 "3.5/照片.jpg"）
                        rel = file_path.relative_to(school_dir)
                        # 压缩包内路径：姓名/学校名/相对路径
                        arcname = str(Path(owner_name) / school_dir.name / rel)
                        zf.write(file_path, arcname)

        return zip_path


    def delete_directory(self, target_dir: Path) -> None:
        target_dir = Path(target_dir).resolve()
        self._resolve_templates_parts(target_dir)
        if not target_dir.exists() or not target_dir.is_dir():
            raise FileNotFoundError(f"目录不存在：{target_dir}")
        shutil.rmtree(target_dir)

    def bundle_period(self, target_dir: Path) -> tuple[int, int]:
        relative_parts = self._resolve_templates_parts(Path(target_dir).resolve())
        bundle_name = relative_parts[0]
        match = BUNDLE_PERIOD_PATTERN.search(bundle_name)
        if match is None:
            raise ValueError(f"无法从目录名解析年月：{bundle_name}")

        year = int(match.group("year"))
        month = int(match.group("month"))
        if not 1 <= month <= 12:
            raise ValueError(f"目录名中的月份无效：{bundle_name}")
        return year, month

    @staticmethod
    def bundle_owner_name(bundle_name: str) -> str:
        match = BUNDLE_PERIOD_PATTERN.search(bundle_name)
        if match is None:
            raise ValueError(f"无法从目录名解析姓名：{bundle_name}")
        owner_name = bundle_name[:match.start()].rstrip("-").strip()
        if not owner_name:
            raise ValueError(f"无法从目录名解析姓名：{bundle_name}")
        return owner_name

    def _bundle_school_paths(self, bundle_dir: Path) -> list[Path]:
        bundle_dir = Path(bundle_dir).resolve()
        legacy_owner_dir = self._legacy_owner_dir(bundle_dir)
        school_paths = [
            child
            for child in bundle_dir.iterdir()
            if child.is_dir() and (legacy_owner_dir is None or child != legacy_owner_dir)
        ]
        if legacy_owner_dir is not None:
            school_paths.extend(child for child in legacy_owner_dir.iterdir() if child.is_dir())
        return sorted(school_paths, key=lambda item: item.name)

    def _legacy_owner_dir(self, bundle_dir: Path) -> Path | None:
        try:
            owner_folder = sanitize_filename(self.bundle_owner_name(bundle_dir.name), "工作目录")
        except ValueError:
            return None
        candidate = bundle_dir / owner_folder
        if candidate.exists() and candidate.is_dir():
            return candidate
        return None

    def _resolve_templates_parts(self, target_dir: Path) -> tuple[str, ...]:

        templates_root = self.templates_dir.resolve()
        try:
            relative_path = target_dir.relative_to(templates_root)
        except ValueError as error:
            raise ValueError("只能操作 templates 目录中的文件夹") from error
        if not relative_path.parts:
            raise ValueError("目标目录无效")
        return relative_path.parts

    @staticmethod
    def _next_photo_index(date_dir: Path) -> int:
        highest_index = 0
        for file_path in date_dir.iterdir():
            if not file_path.is_file():
                continue
            match = PHOTO_NAME_PATTERN.match(file_path.stem)
            if not match:
                continue
            if match.group("prefix") != date_dir.name:
                continue
            highest_index = max(highest_index, int(match.group("index")))
        return highest_index

    @staticmethod
    def _month_day_sort_key(path: Path) -> tuple[int, int, str]:
        try:
            month_text, day_text = path.name.split(".", 1)
            return int(month_text), int(day_text), path.name
        except ValueError:
            return 999, 999, path.name

    @staticmethod
    def _photo_sort_key(path: Path) -> tuple[int, str]:
        match = PHOTO_NAME_PATTERN.match(path.stem)
        if match:
            return int(match.group("index")), path.name
        return 999999, path.name


__all__ = [
    "PROJECT_DIR",
    "SCHOOLS_DIR",
    "TEMPLATES_DIR",
    "PACKAGES_DIR",
    "IMAGE_SUFFIXES",
    "ensure_app_directories",
    "SchoolPresetRepository",
    "TemplateService",
]
