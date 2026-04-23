#!/usr/bin/env python3
"""
删除猫实体文件夹中：按文件名排序后的「最后两张」.png，以及该文件夹内所有 .json。

示例根目录：D:\\datasets\\cat
  cat_171331/
    image_022.jpg
    image_035.png   <- 若仅两张 png，排序后二者即为「最后两张」，会被删除
    image_048.png
    info.json       <- 删除

用法：
  python cleanup_cat_dataset_png_json.py --root D:/datasets/cat
  python cleanup_cat_dataset_png_json.py --root D:/datasets/cat --dry-run
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def iter_entity_dirs(root: Path) -> list[Path]:
    """只处理 root 下一层子文件夹（每个猫实体目录）。"""
    if not root.is_dir():
        raise FileNotFoundError(root)
    return sorted([p for p in root.iterdir() if p.is_dir()], key=lambda p: p.name.lower())


def png_files_sorted(folder: Path) -> list[Path]:
    return sorted(folder.glob("*.png"), key=lambda p: p.name.lower())


def json_files(folder: Path) -> list[Path]:
    return sorted(folder.glob("*.json"), key=lambda p: p.name.lower())


def main() -> int:
    parser = argparse.ArgumentParser(description="删除每个实体文件夹内最后 2 张 PNG 及全部 JSON")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(r"D:\datasets\cat"),
        help="数据集根目录（其下每个子文件夹为一个实体，如 cat_171331）",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="只打印将要删除的文件，不实际删除",
    )
    args = parser.parse_args()

    root: Path = args.root.resolve()
    dry = args.dry_run

    try:
        dirs = iter_entity_dirs(root)
    except FileNotFoundError as e:
        print(f"错误: {e}", file=sys.stderr)
        return 1

    if not dirs:
        print(f"在 {root} 下未发现子文件夹。")
        return 0

    deleted_png = 0
    deleted_json = 0
    for folder in dirs:
        pngs = png_files_sorted(folder)
        # 「最后两张」：按文件名升序后的末尾两个；不足 2 张则删已有全部 png
        to_del_png = pngs[-2:] if len(pngs) >= 2 else pngs[:]
        jsons = json_files(folder)

        for p in to_del_png + jsons:
            if dry:
                print(f"[dry-run] 将删除: {p}")
            else:
                try:
                    p.unlink()
                    print(f"已删除: {p}")
                except OSError as e:
                    print(f"删除失败 {p}: {e}", file=sys.stderr)
                    continue
                if p.suffix.lower() == ".png":
                    deleted_png += 1
                elif p.suffix.lower() == ".json":
                    deleted_json += 1

        if dry:
            deleted_png += len(to_del_png)
            deleted_json += len(jsons)

    print(
        f"\n完成。实体目录数: {len(dirs)}。"
        + (f"（dry-run，预计删除 PNG: {deleted_png}, JSON: {deleted_json}）" if dry else f" PNG: {deleted_png}, JSON: {deleted_json}")
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
