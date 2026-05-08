#!/usr/bin/env python3
"""
批量重命名数据集目录和文件名。

示例：
    python scripts/rename_cat_dataset_with_prefix.py "D:\\datasets\\cat" --prefix "B-"

效果：
1) 把数字目录改名为 B-001 / B-002 ...
2) 把目录内文件改名为 B-xxx.ext
"""

from __future__ import annotations

import argparse
import re
import uuid
from pathlib import Path


def _normalize_file_name(file_name: str, prefix: str) -> str:
    p = Path(file_name)
    stem = p.stem
    suffix = p.suffix

    # 把 B-0001_000.JPG 规范成 B-0001.JPG（仅移除末尾的 _000）
    if stem.endswith("_000"):
        stem = stem[:-4]
    # 兜底：若末尾是 _数字（如 _001 / _123），也移除
    stem = re.sub(r"_\d+$", "", stem)

    if not stem.startswith(prefix):
        stem = f"{prefix}{stem}"

    return f"{stem}{suffix}"


def rename_files_in_dir(folder: Path, prefix: str, width: int = 3) -> None:
    files = []
    for file_path in sorted(folder.iterdir()):
        if not file_path.is_file():
            continue
        files.append(file_path)

    # 两阶段重命名：先转临时名，再转最终名，避免目标名冲突
    temp_paths: list[tuple[Path, Path]] = []
    for file_path in files:
        tmp_name = f"__tmp__{uuid.uuid4().hex}{file_path.suffix}"
        tmp_path = folder / tmp_name
        file_path.rename(tmp_path)
        temp_paths.append((file_path, tmp_path))

    for idx, (old_path, tmp_path) in enumerate(temp_paths, start=1):
        new_name = f"{prefix}{idx:0{width}d}.jpg"
        target = folder / new_name
        if target.exists():
            raise FileExistsError(f"目标文件已存在，无法重命名: {target}")
        tmp_path.rename(target)
        if old_path.name == new_name:
            continue
        print(f"[FILE] {old_path.name} -> {new_name}")


def rename_numeric_folders(root: Path, prefix: str, width: int = 3) -> None:
    prefixed_re = re.compile(rf"{re.escape(prefix)}\d+$")

    # 兼容两种传参：
    # 1) 传父目录（其下有 0/1/... 或 B-001/B-002...）
    # 2) 直接传单个目录（如 D:\datasets\train\0）
    if root.name.isdigit() or prefixed_re.fullmatch(root.name):
        numeric_folders = [root] if root.name.isdigit() else []
        prefixed_folders = [root] if prefixed_re.fullmatch(root.name) else []
    else:
        numeric_folders = [p for p in root.iterdir() if p.is_dir() and p.name.isdigit()]
        prefixed_folders = [
            p for p in root.iterdir() if p.is_dir() and prefixed_re.fullmatch(p.name)
        ]

    numeric_folders.sort(key=lambda p: int(p.name))
    prefixed_folders.sort(key=lambda p: int(p.name[len(prefix):]))
    all_target_folders = numeric_folders + prefixed_folders

    # 先重命名文件，再改目录名，避免路径失效。
    for folder in all_target_folders:
        rename_files_in_dir(folder, prefix, width=width)

    shift = 1 if numeric_folders and min(int(p.name) for p in numeric_folders) == 0 else 0
    for folder in numeric_folders:
        num = int(folder.name)
        new_folder_name = f"{prefix}{num + shift:0{width}d}"
        target = folder.parent / new_folder_name
        if target.exists():
            raise FileExistsError(f"目标目录已存在，无法重命名: {target}")
        folder.rename(target)
        print(f"[DIR ] {folder.name} -> {new_folder_name}")


def main() -> None:
    parser = argparse.ArgumentParser(description="批量为目录和文件名添加前缀")
    parser.add_argument(
        "root",
        nargs="?",
        default=r"D:\datasets\train",
        help=r"根目录（或单个目录），默认 D:\datasets\train",
    )
    parser.add_argument("--prefix", default="B-", help="前缀，默认 B-")
    parser.add_argument("--width", type=int, default=3, help="目录编号补零位数，默认 3")
    args = parser.parse_args()

    root = Path(args.root)
    if not root.exists() or not root.is_dir():
        raise NotADirectoryError(f"目录不存在或不可用: {root}")

    rename_numeric_folders(root, args.prefix, args.width)
    print("完成。")


if __name__ == "__main__":
    main()
