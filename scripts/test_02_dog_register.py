#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
脚本 2：用本地图片批量注册宠物狗（多图接口）

每张狗使用同一子文件夹内、按文件名排序后的前 2 张图，调用
POST /api/v1/registration/dog/multi-image：
  第 1 张 → vectorTypes=FRONT
  第 2 张 → vectorTypes=SIDE

批量模式：
  - ``data_root`` 指向父目录，其下子文件夹名为 ``1``、``2``、…（数字目录名）
  - ``folder_start``：从第几个子文件夹开始（默认 ``1``）
  - ``count``：从 ``folder_start`` 起**连续**处理多少个文件夹（例如 ``folder_start=5``、``count=10`` → 使用 ``5``～``14``）
  - 某序号**无文件夹**、**图片不足 2 张**或**注册接口报错**时**跳过**该项并继续，最后汇总成功/跳过数量

单目录模式：
  - ``data_dir`` 设为非空路径时，只注册 1 只，并忽略 ``data_root`` / ``count``

**运行方式**：修改文件末尾的 ``CONFIG`` 字典，然后执行::

  python scripts/test_02_dog_register.py

登录密码默认 123456；``random_owner=True`` 时从脚本 1 写入的 jsonl 随机选主人。

犬只的经纬度、地址与当前用户在 ``GET /user/me`` 中一致。
"""

from __future__ import annotations

import json
import mimetypes
import os
import random
import re
import sys
from pathlib import Path

try:
    import requests
except ImportError:
    print("请先安装: pip install requests", file=sys.stderr)
    sys.exit(1)

DEFAULT_BASE_URL = "http://localhost:8080"
API_PREFIX = "/api/v1"
DEFAULT_DATA_ROOT = r"C:\Users\16105\Desktop\dog"
ALLOWED_IMAGE_EXT = (".jpg", ".jpeg", ".png", ".bmp", ".webp")


def _default_users_manifest_path() -> Path:
    return Path(__file__).resolve().parent / "_test_registered_users.jsonl"


def _users_manifest_path() -> Path:
    raw = os.environ.get("TEST_REGISTERED_USERS_MANIFEST", "").strip()
    return Path(raw) if raw else _default_users_manifest_path()


def load_users_from_manifest(manifest: Path) -> list[dict]:
    if not manifest.is_file():
        raise FileNotFoundError(f"清单不存在: {manifest.resolve()}\n请先运行脚本 1 注册用户（会追加写入该文件）。")
    users: list[dict] = []
    with open(manifest, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            u = obj.get("username")
            if u:
                users.append({"username": str(u), "userId": obj.get("userId")})
    return users


def _api_url(base_url: str, path: str) -> str:
    base = base_url.rstrip("/")
    p = path if path.startswith("/") else f"/{path}"
    return f"{base}{API_PREFIX}{p}"


def fetch_my_profile(base_url: str, token: str) -> dict:
    """GET /user/me，返回 data 对象（含 latitude/longitude/address）。"""
    url = _api_url(base_url, "/user/me")
    resp = requests.get(
        url,
        headers={"Authorization": f"Bearer {token}"},
        timeout=30,
    )
    resp.raise_for_status()
    data = resp.json()
    if data.get("code") != 200:
        raise RuntimeError(data.get("message") or resp.text)
    return data.get("data") or {}


def login(base_url: str, username: str, password: str) -> str:
    url = _api_url(base_url, "/auth/login")
    resp = requests.post(
        url,
        json={"username": username, "password": password},
        headers={"Content-Type": "application/json"},
        timeout=30,
    )
    resp.raise_for_status()
    data = resp.json()
    if data.get("code") != 200:
        raise RuntimeError(data.get("message") or resp.text)
    token = (data.get("data") or {}).get("token")
    if not token:
        raise RuntimeError("登录响应中无 token")
    return token


def list_sorted_images(folder: Path) -> list[Path]:
    if not folder.is_dir():
        raise FileNotFoundError(f"目录不存在或不是文件夹: {folder}")
    imgs = [
        p
        for p in folder.iterdir()
        if p.is_file() and p.suffix.lower() in ALLOWED_IMAGE_EXT
    ]
    imgs.sort(key=lambda p: p.name.lower())
    return imgs


def register_dog_multi_image(
    base_url: str,
    token: str,
    *,
    image_paths: list[Path],
    vector_types: list[str],
    name: str,
    breed: str,
    color: str,
    gender: str,
    birth_date: str,
    description: str,
    status: str,
    latitude: float | None,
    longitude: float | None,
    address: str | None,
    read_timeout_sec: float = 600.0,
) -> dict:
    if len(image_paths) != len(vector_types):
        raise ValueError("图片数量与 vectorTypes 数量不一致")

    url = _api_url(base_url, "/registration/dog/multi-image")

    data: list[tuple[str, str]] = [
        ("name", name),
        ("breed", breed),
        ("color", color),
        ("gender", gender),
        ("birthDate", birth_date),
        ("description", description),
        ("status", status),
    ]
    if latitude is not None:
        data.append(("latitude", str(latitude)))
    if longitude is not None:
        data.append(("longitude", str(longitude)))
    if address:
        data.append(("address", address))
    for vt in vector_types:
        data.append(("vectorTypes", vt))

    files: list[tuple[str, tuple[str, object, str]]] = []
    file_handles: list[object] = []
    try:
        for p in image_paths:
            mime = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
            fh = open(p, "rb")
            file_handles.append(fh)
            files.append(("files", (p.name, fh, mime)))

        # 连接 30s + 读超时（后端抽特征 / Milvus 可能很慢）
        timeout = (30, float(read_timeout_sec))
        print(f"  正在上传并注册（读超时最长 {int(read_timeout_sec)}s）…", flush=True)
        resp = requests.post(
            url,
            headers={"Authorization": f"Bearer {token}"},
            data=data,
            files=files,
            timeout=timeout,
        )
    finally:
        for fh in file_handles:
            try:
                fh.close()
            except Exception:
                pass

    try:
        body = resp.json()
    except Exception:
        raise RuntimeError(f"非 JSON 响应 {resp.status_code}: {resp.text[:800]}")

    if body.get("code") != 200:
        raise RuntimeError(body.get("message") or str(body))
    return body.get("data") or {}


def _dog_name_for_index(folder_index: int, name_arg: str) -> str:
    if name_arg.strip():
        return f"{name_arg.strip()}_{folder_index}"
    return str(folder_index)


def _dog_name_for_folder(folder_name: str, default_index: int, name_arg: str) -> str:
    if name_arg.strip():
        return f"{name_arg.strip()}_{folder_name}"
    return folder_name or str(default_index)


def _build_folder_name(index: int, folder_prefix: str, folder_width: int) -> str:
    if folder_prefix:
        return f"{folder_prefix}{index:0{folder_width}d}"
    return str(index)


def _discover_folders_by_pattern(root: Path, folder_prefix: str) -> list[tuple[int, Path]]:
    if not root.is_dir():
        return []
    if folder_prefix:
        pat = re.compile(rf"^{re.escape(folder_prefix)}(\d+)$")
    else:
        pat = re.compile(r"^(\d+)$")
    items: list[tuple[int, Path]] = []
    for p in root.iterdir():
        if not p.is_dir():
            continue
        m = pat.match(p.name)
        if not m:
            continue
        items.append((int(m.group(1)), p))
    items.sort(key=lambda x: x[0])
    return items


def main(cfg: dict) -> int:
    base_url = str(cfg.get("base_url") or DEFAULT_BASE_URL).strip().rstrip("/")
    data_root = str(cfg.get("data_root") or DEFAULT_DATA_ROOT).strip()
    count = int(cfg.get("count") or 1)
    data_dir = str(cfg.get("data_dir") or "").strip()
    random_owner = bool(cfg.get("random_owner"))
    username = str(cfg.get("username") or "").strip()
    password = str(cfg.get("password") or "123456")
    users_manifest = str(cfg.get("users_manifest") or "").strip()
    name_arg = str(cfg.get("name") or "")
    breed = str(cfg.get("breed") or "未知")
    color = str(cfg.get("color") or "未知")
    gender = str(cfg.get("gender") or "UNKNOWN")
    birth_date = str(cfg.get("birth_date") or "2020-01-01")
    description = str(cfg.get("description") or "脚本 test_02 多图注册")
    status = str(cfg.get("status") or "ACTIVE")
    try:
        register_timeout_sec = float(cfg.get("register_timeout_sec", 600))
    except (TypeError, ValueError):
        register_timeout_sec = 600.0
    if register_timeout_sec < 60:
        register_timeout_sec = 60.0

    try:
        folder_start = int(cfg.get("folder_start", 1))
    except (TypeError, ValueError):
        folder_start = 1
    if folder_start < 1:
        print("folder_start 须 >= 1", file=sys.stderr)
        return 2
    folder_prefix = str(cfg.get("folder_prefix") or "B-")
    try:
        folder_width = int(cfg.get("folder_width", 3))
    except (TypeError, ValueError):
        folder_width = 3
    if folder_width < 1:
        folder_width = 1
    auto_discover_folders = bool(cfg.get("auto_discover_folders", True))

    manifest = Path(users_manifest) if users_manifest else _users_manifest_path()

    if random_owner and username:
        print("请勿同时设置 random_owner=True 与 username", file=sys.stderr)
        return 2

    if random_owner:
        try:
            pool = load_users_from_manifest(manifest)
        except FileNotFoundError as e:
            print(e, file=sys.stderr)
            return 2
        if not pool:
            print(f"清单中无有效用户行: {manifest.resolve()}", file=sys.stderr)
            return 2
        owner = random.choice(pool)
        login_username = owner["username"]
        print(
            "随机主人:",
            json.dumps(owner, ensure_ascii=False),
            "（来自",
            str(manifest.resolve()),
            "）",
        )
    elif username:
        login_username = username
    else:
        print("请在 CONFIG 中设置 random_owner=True，或填写 username", file=sys.stderr)
        return 2

    single_dir = Path(data_dir) if data_dir else None
    if single_dir:
        if name_arg.strip():
            folder_jobs = [(single_dir, name_arg.strip())]
        else:
            folder_jobs = [(single_dir, (single_dir.name or "dog").strip() or "dog")]
    else:
        root = Path(data_root)
        folder_jobs = []
        if auto_discover_folders:
            discovered = _discover_folders_by_pattern(root, folder_prefix)
            if not discovered:
                print(
                    f"未发现匹配目录：root={root.resolve()} prefix={folder_prefix!r}",
                    file=sys.stderr,
                )
                return 2
            selected = [it for it in discovered if it[0] >= folder_start]
            if count > 0:
                selected = selected[:count]
            if not selected:
                print(
                    f"未找到符合范围的目录：folder_start={folder_start} count={count}",
                    file=sys.stderr,
                )
                return 2
            for seq, (folder_index, sub) in enumerate(selected, start=1):
                dog_name = _dog_name_for_folder(sub.name, folder_index, name_arg)
                folder_jobs.append((sub, dog_name))
            print(
                f"批量模式(自动扫描): prefix={folder_prefix!r} 起始={folder_start} 实际任务={len(folder_jobs)}",
                flush=True,
            )
        else:
            if count < 1:
                print("count 须 >= 1", file=sys.stderr)
                return 2
            folder_end = folder_start + count - 1
            for folder_index in range(folder_start, folder_start + count):
                folder_name = _build_folder_name(folder_index, folder_prefix, folder_width)
                sub = root / folder_name
                dog_name = _dog_name_for_index(folder_index, name_arg)
                folder_jobs.append((sub, dog_name))
            print(
                f"批量范围: 子文件夹 {folder_start}～{folder_end}（共 {count} 项），prefix={folder_prefix!r}",
                flush=True,
            )

    print("登录用户:", login_username)
    try:
        token = login(base_url, login_username, password)
    except Exception as e:
        print("登录失败:", e, file=sys.stderr)
        return 1

    try:
        profile = fetch_my_profile(base_url, token)
    except Exception as e:
        print("获取当前用户资料失败:", e, file=sys.stderr)
        return 1

    owner_lat = profile.get("latitude")
    owner_lon = profile.get("longitude")
    raw_addr = profile.get("address")
    owner_addr = (raw_addr.strip() if isinstance(raw_addr, str) else None) or None
    print(
        "犬只位置与用户一致:",
        json.dumps(
            {"latitude": owner_lat, "longitude": owner_lon, "address": owner_addr},
            ensure_ascii=False,
        ),
    )

    vector_types = ["FRONT", "SIDE"]
    total = len(folder_jobs)
    success_n = 0
    skip_n = 0

    for idx, (folder, dog_name) in enumerate(folder_jobs, start=1):
        try:
            images = list_sorted_images(folder)
        except FileNotFoundError as e:
            skip_n += 1
            print(f"[{idx}/{total}] 跳过（无目录或不是文件夹）: {e}", flush=True)
            continue

        if len(images) < 2:
            skip_n += 1
            print(
                f"[{idx}/{total}] 跳过（图片不足 2 张）: {folder.resolve()} 仅有 {len(images)} 张",
                flush=True,
            )
            if images:
                print(f"  已有: {[p.name for p in images]}", flush=True)
            continue

        chosen = images[:2]
        print(f"[{idx}/{total}] 目录: {folder.resolve()}")
        print(f"  犬名: {dog_name}  图片: {[p.name for p in chosen]}  vectorTypes: {vector_types}")

        try:
            data = register_dog_multi_image(
                base_url,
                token,
                image_paths=chosen,
                vector_types=vector_types,
                name=dog_name,
                breed=breed,
                color=color,
                gender=gender,
                birth_date=birth_date,
                description=description,
                status=status,
                latitude=owner_lat if owner_lat is not None else None,
                longitude=owner_lon if owner_lon is not None else None,
                address=owner_addr,
                read_timeout_sec=register_timeout_sec,
            )
        except Exception as e:
            skip_n += 1
            print(f"[{idx}/{total}] 跳过（注册接口报错）: {e}", flush=True)
            continue

        success_n += 1
        print(f"  成功: {json.dumps(data, ensure_ascii=False, default=str)}")

    print(
        f"全部跑完：成功注册 {success_n} 只，跳过 {skip_n} 项（共 {total} 项任务）。",
        flush=True,
    )
    return 0 if success_n > 0 else 1


# =============================================================================
# 运行参数：只改这里，不要依赖命令行参数。
# =============================================================================
CONFIG = {
    # 后端根地址（不含 /api/v1）
    "base_url": "http://localhost:8080",
    # 批量：父目录下子文件夹；从 folder_start 起连续处理 count 个
    "data_root": r"D:\datasets\self_dog_泰迪",
    "folder_start": 1,
    "count": 43,
    # 子目录命名支持：
    # 1) folder_prefix="B-" + folder_width=3 -> B-001/B-002...
    # 2) folder_prefix="" -> 1/2/3...
    "folder_prefix": "B-",
    "folder_width": 3,
    # True: 按实际存在目录自动扫描（推荐）；False: 严格按 folder_start/count 生成目录名
    "auto_discover_folders": True,
    # 单目录：填绝对路径则只注册 1 只，并忽略 data_root / count
    "data_dir": "",
    # True：从脚本 1 生成的 _test_registered_users.jsonl 随机选主人
    "random_owner": True,
    # 与 random_owner 二选一：指定登录用户名
    "username": "",
    "password": "123456",
    # 用户清单路径，空则 scripts/_test_registered_users.jsonl
    "users_manifest": "",
    # 犬名：批量时为「前缀_序号」；空则用序号 1、2、…
    "name": "",
    "breed": "泰迪",
    "color": "橘黄",
    "gender": "UNKNOWN",
    "birth_date": "2020-01-01",
    "description": "脚本 test_02 多图注册",
    "status": "ACTIVE",
    # 多图注册单次请求读超时（秒）；AI+Milvus 易超 120s，默认 600
    "register_timeout_sec": 600,
}


if __name__ == "__main__":
    raise SystemExit(main(CONFIG))
