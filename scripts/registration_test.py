#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
后端犬只注册测试脚本

功能：
1. 使用指定用户账号登录，删除该用户下所有已注册犬只
2. 使用 DogFaceNet 数据集前 10 个文件夹的图片，在该用户下批量注册

使用方式（请把 YOUR_USERNAME、YOUR_PASSWORD 换成真实账号）：
  # 用 admin 测试（用户 id=1）：
  python scripts/registration_test.py --username admin --password admin123 --required-user-id 1
  # 用用户 id=2 的账号：
  python scripts/registration_test.py --username YOUR_USERNAME --password YOUR_PASSWORD

环境变量（可选）：
  REGISTRATION_BASE_URL  后端地址，默认 http://localhost:8080
  USER2_USERNAME         登录用户名
  USER2_PASSWORD         登录密码
  DOGFACENET_PATH        数据集路径，默认 D:\datasets\dogfacenet
"""

import argparse
import os
import sys
from pathlib import Path

try:
    import requests
except ImportError:
    print("请先安装 requests: pip install requests")
    sys.exit(1)

# 默认配置
DEFAULT_BASE_URL = "http://localhost:8080"
API_PREFIX = "/api/v1"  # 登录等接口统一前缀，如 /api/v1/auth/login
DEFAULT_DATASET_PATH = r"D:\datasets\dogfacenet"
ALLOWED_IMAGE_EXT = (".jpg", ".jpeg", ".png", ".bmp", ".webp")


def _api_url(base_url: str, path: str) -> str:
    """拼接带 /api/v1 前缀的接口地址。path 以 / 开头，如 /auth/login。"""
    base = base_url.rstrip("/")
    return f"{base}{API_PREFIX}{path}" if path.startswith("/") else f"{base}{API_PREFIX}/{path}"


def env_or_default(key: str, default: str) -> str:
    return os.environ.get(key, default).strip() or default


def login(base_url: str, username: str, password: str, require_user_id: int | None = 2) -> str:
    """登录获取 JWT token。若 require_user_id 非空则校验当前用户 id 与之一致。"""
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
        raise RuntimeError(f"登录失败: {data.get('message', resp.text)}")
    payload = data.get("data") or {}
    token = payload.get("token")
    if not token:
        raise RuntimeError("登录响应中无 token")
    if require_user_id is not None:
        user_id = (payload.get("userInfo") or {}).get("userId")
        if user_id != require_user_id:
            raise RuntimeError(
                f"当前登录用户 id 为 {user_id}，本脚本要求用户 id={require_user_id}。请使用 id=2 的账号。"
            )
    return token


def list_my_dogs(base_url: str, token: str) -> list:
    """获取当前用户的犬只列表。"""
    url = _api_url(base_url, "/user/dogs")
    resp = requests.get(
        url,
        headers={"Authorization": f"Bearer {token}"},
        timeout=30,
    )
    resp.raise_for_status()
    data = resp.json()
    if data.get("code") != 200:
        raise RuntimeError(f"获取犬只列表失败: {data.get('message', resp.text)}")
    return data.get("data") or []


def delete_dog(base_url: str, token: str, dog_id: int) -> None:
    """删除指定犬只。"""
    url = _api_url(base_url, f"/user/dogs/{dog_id}")
    resp = requests.delete(
        url,
        headers={"Authorization": f"Bearer {token}"},
        timeout=30,
    )
    resp.raise_for_status()
    data = resp.json()
    if data.get("code") != 200:
        raise RuntimeError(f"删除犬只 {dog_id} 失败: {data.get('message', resp.text)}")


def collect_images_from_first_n_folders(dataset_path: str, n: int = 10) -> list[tuple[str, Path]]:
    """
    从数据集根目录下按名称排序取前 n 个文件夹，每个文件夹下的全部图片都纳入。
    返回 [(dog_name, image_path), ...]，同一文件夹的 dog_name 相同（如 0 文件夹下 0.0–0.4 五张均为 "0"）。
    """
    root = Path(dataset_path)
    if not root.is_dir():
        raise FileNotFoundError(f"数据集路径不存在: {dataset_path}")

    folders = sorted([p for p in root.iterdir() if p.is_dir()])
    if len(folders) < n:
        print(f"警告: 仅有 {len(folders)} 个文件夹，将使用全部（请求前 {n} 个）")
    selected = folders[:n]
    result = []
    for folder in selected:
        dog_name = folder.name
        images = [
            f for f in folder.iterdir()
            if f.is_file() and f.suffix.lower() in ALLOWED_IMAGE_EXT
        ]
        images.sort(key=lambda p: p.name)
        if not images:
            print(f"跳过空文件夹（无图片）: {folder}")
            continue
        for img in images:
            result.append((dog_name, img))
    return result


def register_dog_image(
    base_url: str,
    token: str,
    name: str,
    image_path: Path,
    breed: str = "未知",
    color: str = "未知",
    gender: str = "UNKNOWN",
    birth_date: str = "",
    description: str = "",
    registration_type: str = "IMAGE",
    vector_type: str = "NOSE",
) -> None:
    """单张图片注册犬只。"""
    url = _api_url(base_url, "/registration/dog/image")
    with open(image_path, "rb") as f:
        files = {"file": (image_path.name, f, "application/octet-stream")}
        form = {
            "name": name,
            "breed": breed,
            "color": color,
            "gender": gender,
            "birthDate": birth_date or "2020-01-01",
            "description": description,
            "registrationType": registration_type,
            "vectorType": vector_type,
        }
        resp = requests.post(
            url,
            headers={"Authorization": f"Bearer {token}"},
            files=files,
            data=form,
            timeout=60,
        )
    resp.raise_for_status()
    data = resp.json()
    if data.get("code") != 200:
        raise RuntimeError(f"注册犬只 [{name}] 失败: {data.get('message', resp.text)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="后端犬只注册测试：先清空用户2的犬只，再用 DogFaceNet 前10个文件夹注册")
    parser.add_argument("--base-url", default=env_or_default("REGISTRATION_BASE_URL", DEFAULT_BASE_URL), help="后端 base URL")
    parser.add_argument("--username", default=env_or_default("USER2_USERNAME", "admin"), help="用户 id=2 的用户名")
    parser.add_argument("--password", default=env_or_default("USER2_PASSWORD", "admin123"), help="用户 id=2 的密码")
    parser.add_argument("--dataset", default=env_or_default("DOGFACENET_PATH", DEFAULT_DATASET_PATH), help="DogFaceNet 数据集路径")
    parser.add_argument("--num-folders", type=int, default=10, help="使用前 N 个文件夹（默认 10）")
    parser.add_argument("--required-user-id", type=int, default=2, metavar="ID",
                        help="校验登录用户 id，一致才继续（默认 2）。用 admin 测试可传 1")
    args = parser.parse_args()

    if not args.username or not args.password:
        print("请提供登录用户名和密码：")
        print("  方式1: 环境变量 USER2_USERNAME、USER2_PASSWORD")
        print("  方式2: 命令行 --username xxx --password xxx")
        sys.exit(1)

    base_url = args.base_url.rstrip("/")
    print(f"后端: {base_url}")
    print(f"数据集: {args.dataset}，前 {args.num_folders} 个文件夹")
    print("登录中...")
    token = login(base_url, args.username, args.password, require_user_id=args.required_user_id)
    print("登录成功")

    # 1. 删除该用户下已有犬只
    dogs = list_my_dogs(base_url, token)
    print(f"当前用户犬只数量: {len(dogs)}")
    for d in dogs:
        dog_id = d.get("id")
        name = d.get("name", "?")
        if dog_id is not None:
            print(f"  删除: id={dog_id}, name={name}")
            delete_dog(base_url, token, dog_id)
    if dogs:
        print("已删除全部已有犬只")
    else:
        print("无需删除")

    # 2. 收集前 N 个文件夹的首张图片
    try:
        items = collect_images_from_first_n_folders(args.dataset, args.num_folders)
    except FileNotFoundError as e:
        print(e)
        sys.exit(1)
    if not items:
        print("未找到任何可用的图片，退出")
        sys.exit(1)
    print(f"将注册 {len(items)} 张图片（前 {args.num_folders} 个文件夹内全部图片）")

    # 3. 逐个注册（均在当前登录用户，即用户 id=2 下）
    for i, (dog_name, image_path) in enumerate(items, 1):
        print(f"[{i}/{len(items)}] 注册: {dog_name} <- {image_path}")
        try:
            register_dog_image(base_url, token, dog_name, image_path)
            print(f"  成功")
        except Exception as e:
            print(f"  失败: {e}")
            raise

    print("全部注册完成")


if __name__ == "__main__":
    main()
