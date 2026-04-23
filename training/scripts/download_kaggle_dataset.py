#!/usr/bin/env python3
"""
使用 Kaggle API 下载数据集（调用本仓库所用 Python / venv，不依赖系统 PATH 里的 `kaggle.exe`）。

前置条件
----------
1. ``pip install kaggle``
2. 将 ``kaggle.json`` 放到 ``%USERPROFILE%\\.kaggle\\kaggle.json``
3. 浏览器打开对应数据集页面并同意条款（否则可能出现 403）

默认下载：**Cat Individual Images**，slug：``timost1234/cat-individuals``

用法（建议在 ``training`` 目录下执行）::

  cd training
  python scripts/download_kaggle_dataset.py
  python scripts/download_kaggle_dataset.py --out D:/datasets/kaggle_cat_individuals
  python scripts/download_kaggle_dataset.py --dataset username/other-dataset --no-unzip
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="从 Kaggle 下载数据集（Python API）")
    parser.add_argument(
        "--dataset",
        default="timost1234/cat-individuals",
        help='Kaggle 数据集 slug，形如 "owner/name"',
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(r"D:\datasets\kaggle_cat_individuals"),
        help="解压/下载目标目录（不存在会自动创建）",
    )
    parser.add_argument(
        "--no-unzip",
        action="store_true",
        help="仅下载 zip，不解压（默认会解压）",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="强制重新下载（覆盖已有文件）",
    )
    args = parser.parse_args()
    unzip = not args.no_unzip

    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
    except ImportError:
        print(
            "未安装 kaggle 包。请在当前训练环境中执行:\n"
            "  pip install kaggle\n",
            file=sys.stderr,
        )
        return 1

    out: Path = args.out
    out.mkdir(parents=True, exist_ok=True)

    api = KaggleApi()
    try:
        api.authenticate()
    except Exception as e:  # noqa: BLE001 — 给出可读提示
        print(
            "Kaggle 认证失败。请确认:\n"
            "  - 已将 kaggle.json 置于 "
            + str(Path.home() / ".kaggle" / "kaggle.json")
            + "\n"
            f"  - 详情: {e}\n",
            file=sys.stderr,
        )
        return 1

    print(f"数据集: {args.dataset}")
    print(f"目标目录: {out.resolve()}")
    print(f"解压: {unzip}")

    api.dataset_download_files(
        dataset=args.dataset,
        path=str(out),
        unzip=unzip,
        quiet=False,
        force=args.force,
    )
    print("完成。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
