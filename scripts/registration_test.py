#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
后端犬只注册测试脚本

功能：
1. 使用指定用户账号登录，删除该用户下所有已注册犬只
2. 使用 DogFaceNet 数据集指定范围文件夹的图片，在该用户下批量注册

使用方式：
  # 默认使用第 1~10 个文件夹：
  python scripts/registration_test.py --username admin --password admin123 --required-user-id 1

  # 指定第 6~10 个文件夹：
  python scripts/registration_test.py --username admin --password admin123 --required-user-id 1 --start 6 --end 10

  # 只用第 3 个文件夹：
  python scripts/registration_test.py --start 3 --end 3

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


def collect_images_from_folders(dataset_path: str, start: int = 1, end: int = 10) -> list[tuple[str, Path]]:
    """
    从数据集根目录下按名称排序，取第 start 到第 end 个文件夹（含两端，从1开始计数）。
    返回 [(dog_name, image_path), ...]，同一文件夹的 dog_name 相同。
    """
    root = Path(dataset_path)
    if not root.is_dir():
        raise FileNotFoundError(f"数据集路径不存在: {dataset_path}")

    folders = sorted([p for p in root.iterdir() if p.is_dir()])
    total = len(folders)
    if total == 0:
        raise FileNotFoundError(f"数据集路径下无子文件夹: {dataset_path}")

    if start < 1:
        start = 1
    if end > total:
        print(f"警告: 仅有 {total} 个文件夹，end 已调整为 {total}")
        end = total
    if start > end:
        raise ValueError(f"起始编号({start})不能大于结束编号({end})")

    selected = folders[start - 1 : end]
    print(f"共 {total} 个文件夹，选中第 {start}~{end} 个（共 {len(selected)} 个）")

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
    dog_id: int | None = None,
    breed: str = "未知",
    color: str = "未知",
    gender: str = "UNKNOWN",
    birth_date: str = "",
    description: str = "脚本注册",
    registration_type: str = "IMAGE",
    vector_type: str = "NOSE",
) -> int:
    """
    注册犬只图片。
    dog_id=None：创建新 Dog + 第一条 Registration，返回新 dogId。
    dog_id!=None：追加 Registration 到已有 Dog，返回该 dogId。
    """
    if dog_id is None:
        url = _api_url(base_url, "/registration/dog/image")
    else:
        url = _api_url(base_url, f"/registration/dog/{dog_id}/add-image")

    with open(image_path, "rb") as f:
        files = {"file": (image_path.name, f, "application/octet-stream")}
        form = {"vectorType": vector_type}
        if dog_id is None:
            form.update({
                "name": name,
                "breed": breed,
                "color": color,
                "gender": gender,
                "birthDate": birth_date or "2020-01-01",
                "description": description,
                "registrationType": registration_type,
            })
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
    return (data.get("data") or {}).get("dogId", dog_id)


def main() -> None:
    parser = argparse.ArgumentParser(description="后端犬只注册测试：先清空用户犬只，再用 DogFaceNet 指定范围文件夹注册")
    parser.add_argument("--base-url", default=env_or_default("REGISTRATION_BASE_URL", DEFAULT_BASE_URL), help="后端 base URL")
    parser.add_argument("--username", default=env_or_default("USER2_USERNAME", "13919644425"), help="用户 id=8 的用户名")
    parser.add_argument("--password", default=env_or_default("USER2_PASSWORD", "123456"), help="用户 id=8 的密码")
    parser.add_argument("--dataset", default=env_or_default("DOGFACENET_PATH", DEFAULT_DATASET_PATH), help="DogFaceNet 数据集路径")
    parser.add_argument("--start", type=int, default=36, help="起始文件夹编号（从1开始，默认 1）")
    parser.add_argument("--end", type=int, default=45, help="结束文件夹编号（含，默认 10）")
    parser.add_argument("--required-user-id", type=int, default=10, metavar="ID",
                        help="校验登录用户 id，一致才继续（默认 2）。用 admin 测试可传 1")
    args = parser.parse_args()

    if not args.username or not args.password:
        print("请提供登录用户名和密码：")
        print("  方式1: 环境变量 USER2_USERNAME、USER2_PASSWORD")
        print("  方式2: 命令行 --username xxx --password xxx")
        sys.exit(1)

    base_url = args.base_url.rstrip("/")
    print(f"后端: {base_url}")
    print(f"数据集: {args.dataset}，文件夹范围: 第 {args.start} ~ {args.end} 个")
    print("登录中...")
    token = login(base_url, args.username, args.password, require_user_id=args.required_user_id)
    print("登录成功")

    # 1. 删除该用户下已有犬只
    # dogs = list_my_dogs(base_url, token)
    # print(f"当前用户犬只数量: {len(dogs)}")
    # for d in dogs:
    #     # 兼容后端返回多种格式：[{id, name, ...}] 或 [id1, id2, ...]
    #     if isinstance(d, dict):
    #         dog_id = d.get("id")
    #         name = d.get("name") or d.get("dogName") or "?"
    #     else:
    #         dog_id = int(d)
    #         name = str(dog_id)
    #
    #     if dog_id is not None:
    #         print(f"  删除: id={dog_id}, name={name}")
    #         delete_dog(base_url, token, dog_id)
    # if dogs:
    #     print("已删除全部已有犬只")
    # else:
    #     print("无需删除")

    # 2. 收集指定范围文件夹的图片
    try:
        items = collect_images_from_folders(args.dataset, args.start, args.end)
    except (FileNotFoundError, ValueError) as e:
        print(e)
        sys.exit(1)
    if not items:
        print("未找到任何可用的图片，退出")
        sys.exit(1)
    print(f"将注册 {len(items)} 张图片")

    # 3. 逐个注册（同一文件夹内多张图 → 同一只 Dog 的多条 Registration）
    dog_id_map: dict[str, int] = {}  # dog_name -> dogId
    for i, (dog_name, image_path) in enumerate(items, 1):
        existing_dog_id = dog_id_map.get(dog_name)
        action = "追加" if existing_dog_id else "创建"
        print(f"[{i}/{len(items)}] {action}: {dog_name} <- {image_path}")
        try:
            returned_dog_id = register_dog_image(
                base_url, token, dog_name, image_path, dog_id=existing_dog_id
            )
            if returned_dog_id and dog_name not in dog_id_map:
                dog_id_map[dog_name] = returned_dog_id
            print(f"  成功 (dogId={returned_dog_id})")
        except Exception as e:
            print(f"  失败: {e}")
            raise

    print(f"全部注册完成，共 {len(dog_id_map)} 只犬、{len(items)} 条注册记录")


if __name__ == "__main__":
    main()
