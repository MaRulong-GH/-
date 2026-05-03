#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
脚本 1：批量用户注册（POST /api/v1/auth/register）

每次请求均填写 RegisterRequest 全部字段；密码固定为明文 123456；
用户名、手机、邮箱按批次唯一生成；纬度、经度、地址每次随机（中国大陆大致范围）。

每成功注册一人，会向清单文件追加一行 JSON，供脚本 2 的 ``random_owner`` 随机选主人。

**运行方式**：修改文件末尾的 ``CONFIG``，然后执行::

  python scripts/test_01_user_register.py

清单默认 ``scripts/_test_registered_users.jsonl``；可用 ``users_manifest`` 或环境变量
``TEST_REGISTERED_USERS_MANIFEST`` 覆盖路径。
"""

from __future__ import annotations

import json
import os
import random
import sys
import time
from pathlib import Path

try:
    import requests
except ImportError:
    print("请先安装: pip install requests", file=sys.stderr)
    sys.exit(1)

DEFAULT_BASE_URL = "http://localhost:8080"
API_PREFIX = "/api/v1"
FIXED_PASSWORD = "123456"


def _default_users_manifest_path() -> Path:
    return Path(__file__).resolve().parent / "_test_registered_users.jsonl"


def _users_manifest_path() -> Path:
    raw = os.environ.get("TEST_REGISTERED_USERS_MANIFEST", "").strip()
    return Path(raw) if raw else _default_users_manifest_path()


def _append_registered_user(manifest: Path, username: str, user_id) -> None:
    line = json.dumps(
        {"username": username, "userId": user_id},
        ensure_ascii=False,
    )
    manifest.parent.mkdir(parents=True, exist_ok=True)
    with open(manifest, "a", encoding="utf-8") as f:
        f.write(line + "\n")


# 中国大陆大致范围（仅用于造测试数据）
LAT_MIN, LAT_MAX = 24.0, 41.0
LON_MIN, LON_MAX = 108.0, 122.0

# (省/直辖市前缀, 市+区或区) —— 拼接为完整地址前缀，供随机门牌后缀使用
CITIES = [
    ("北京市", "东城区"),
    ("北京市", "西城区"),
    ("北京市", "朝阳区"),
    ("北京市", "海淀区"),
    ("北京市", "丰台区"),
    ("北京市", "石景山区"),
    ("北京市", "通州区"),
    ("北京市", "昌平区"),
    ("北京市", "大兴区"),
    ("上海市", "黄浦区"),
    ("上海市", "徐汇区"),
    ("上海市", "长宁区"),
    ("上海市", "静安区"),
    ("上海市", "普陀区"),
    ("上海市", "虹口区"),
    ("上海市", "杨浦区"),
    ("上海市", "浦东新区"),
    ("上海市", "闵行区"),
    ("上海市", "宝山区"),
    ("上海市", "嘉定区"),
    ("天津市", "和平区"),
    ("天津市", "河东区"),
    ("天津市", "河西区"),
    ("天津市", "南开区"),
    ("天津市", "滨海新区"),
    ("重庆市", "渝中区"),
    ("重庆市", "江北区"),
    ("重庆市", "沙坪坝区"),
    ("重庆市", "九龙坡区"),
    ("重庆市", "南岸区"),
    ("重庆市", "渝北区"),
    ("广东省", "广州市天河区"),
    ("广东省", "广州市越秀区"),
    ("广东省", "广州市海珠区"),
    ("广东省", "深圳市南山区"),
    ("广东省", "深圳市福田区"),
    ("广东省", "深圳市罗湖区"),
    ("广东省", "深圳市宝安区"),
    ("广东省", "深圳市龙岗区"),
    ("广东省", "佛山市禅城区"),
    ("广东省", "东莞市南城区"),
    ("广东省", "珠海市香洲区"),
    ("广东省", "惠州市惠城区"),
    ("广东省", "中山市石岐区"),
    ("广东省", "汕头市金平区"),
    ("江苏省", "南京市鼓楼区"),
    ("江苏省", "南京市玄武区"),
    ("江苏省", "南京市建邺区"),
    ("江苏省", "苏州市姑苏区"),
    ("江苏省", "苏州市工业园区"),
    ("江苏省", "无锡市梁溪区"),
    ("江苏省", "常州市新北区"),
    ("江苏省", "南通市崇川区"),
    ("江苏省", "扬州市邗江区"),
    ("浙江省", "杭州市西湖区"),
    ("浙江省", "杭州市上城区"),
    ("浙江省", "杭州市滨江区"),
    ("浙江省", "宁波市鄞州区"),
    ("浙江省", "温州市鹿城区"),
    ("浙江省", "嘉兴市南湖区"),
    ("浙江省", "绍兴市越城区"),
    ("浙江省", "金华市婺城区"),
    ("浙江省", "台州市椒江区"),
    ("山东省", "济南市历下区"),
    ("山东省", "青岛市市南区"),
    ("山东省", "青岛市崂山区"),
    ("山东省", "烟台市芝罘区"),
    ("山东省", "潍坊市奎文区"),
    ("山东省", "淄博市张店区"),
    ("山东省", "济宁市任城区"),
    ("四川省", "成都市武侯区"),
    ("四川省", "成都市锦江区"),
    ("四川省", "成都市高新区"),
    ("四川省", "绵阳市涪城区"),
    ("四川省", "德阳市旌阳区"),
    ("四川省", "乐山市市中区"),
    ("湖北省", "武汉市洪山区"),
    ("湖北省", "武汉市江汉区"),
    ("湖北省", "武汉市武昌区"),
    ("湖北省", "宜昌市西陵区"),
    ("湖北省", "襄阳市襄城区"),
    ("湖南省", "长沙市岳麓区"),
    ("湖南省", "长沙市芙蓉区"),
    ("湖南省", "株洲市天元区"),
    ("湖南省", "湘潭市雨湖区"),
    ("河南省", "郑州市金水区"),
    ("河南省", "郑州市二七区"),
    ("河南省", "洛阳市西工区"),
    ("河南省", "开封市龙亭区"),
    ("河南省", "新乡市红旗区"),
    ("河北省", "石家庄市长安区"),
    ("河北省", "唐山市路北区"),
    ("河北省", "保定市竞秀区"),
    ("河北省", "廊坊市广阳区"),
    ("辽宁省", "沈阳市和平区"),
    ("辽宁省", "大连市中山区"),
    ("辽宁省", "鞍山市铁东区"),
    ("吉林省", "长春市朝阳区"),
    ("吉林省", "吉林市船营区"),
    ("黑龙江省", "哈尔滨市南岗区"),
    ("黑龙江省", "齐齐哈尔市龙沙区"),
    ("陕西省", "西安市雁塔区"),
    ("陕西省", "西安市未央区"),
    ("陕西省", "咸阳市秦都区"),
    ("山西省", "太原市小店区"),
    ("山西省", "大同市平城区"),
    ("安徽省", "合肥市蜀山区"),
    ("安徽省", "合肥市包河区"),
    ("安徽省", "芜湖市镜湖区"),
    ("福建省", "福州市鼓楼区"),
    ("福建省", "厦门市思明区"),
    ("福建省", "泉州市丰泽区"),
    ("江西省", "南昌市东湖区"),
    ("江西省", "南昌市红谷滩区"),
    ("江西省", "赣州市章贡区"),
    ("云南省", "昆明市五华区"),
    ("云南省", "曲靖市麒麟区"),
    ("贵州省", "贵阳市观山湖区"),
    ("贵州省", "贵阳市南明区"),
    ("广西壮族自治区", "南宁市青秀区"),
    ("广西壮族自治区", "柳州市城中区"),
    ("海南省", "海口市龙华区"),
    ("海南省", "三亚市吉阳区"),
    ("内蒙古自治区", "呼和浩特市赛罕区"),
    ("内蒙古自治区", "包头市昆都仑区"),
    ("新疆维吾尔自治区", "乌鲁木齐市天山区"),
    ("新疆维吾尔自治区", "乌鲁木齐市新市区"),
    ("宁夏回族自治区", "银川市金凤区"),
    ("青海省", "西宁市城西区"),
    ("甘肃省", "兰州市城关区"),
    ("甘肃省", "天水市秦州区"),
    ("西藏自治区", "拉萨市城关区"),
]


def _api_url(base_url: str, path: str) -> str:
    base = base_url.rstrip("/")
    p = path if path.startswith("/") else f"/{path}"
    return f"{base}{API_PREFIX}{p}"


def _random_phone() -> str:
    second = random.choice("3456789")
    rest = "".join(random.choice("0123456789") for _ in range(9))
    return f"1{second}{rest}"


def _username_for_index(ts: int, index: int) -> str:
    """3~20 字符，仅字母数字下划线；批次内唯一。"""
    raw = f"u{ts % 10_000_000:07d}_{index:04d}"
    return raw[:20]


def _random_geo_address() -> tuple[float, float, str]:
    lat = round(random.uniform(LAT_MIN, LAT_MAX), 6)
    lon = round(random.uniform(LON_MIN, LON_MAX), 6)
    prov, area = random.choice(CITIES)
    addr = f"{prov}{area}测试路{random.randint(1, 999)}号{random.randint(1, 50)}层（脚本随机）"
    return lat, lon, addr


def register_one(base_url: str, payload: dict, verbose: bool) -> dict:
    url = _api_url(base_url, "/auth/register")
    if verbose:
        print("POST", url)
        print("Body:", json.dumps({**payload, "password": "***"}, ensure_ascii=False))
    resp = requests.post(
        url,
        json=payload,
        headers={"Content-Type": "application/json"},
        timeout=30,
    )
    try:
        data = resp.json()
    except Exception:
        raise RuntimeError(f"非 JSON 响应 {resp.status_code}: {resp.text[:500]}")
    if data.get("code") != 200:
        raise RuntimeError(data.get("message") or str(data))
    return data.get("data") or {}


def main(cfg: dict) -> int:
    base_url = str(cfg.get("base_url") or DEFAULT_BASE_URL).strip()
    count = int(cfg.get("count") or 1)
    quiet = bool(cfg.get("quiet"))
    reset_manifest = bool(cfg.get("reset_manifest"))
    manifest_raw = str(cfg.get("users_manifest") or "").strip()
    manifest = Path(manifest_raw) if manifest_raw else _users_manifest_path()

    if count < 1:
        print("count 须 >= 1", file=sys.stderr)
        return 2

    if reset_manifest:
        try:
            manifest.unlink(missing_ok=True)
            if not quiet:
                print("已清空清单:", manifest.resolve())
        except OSError as e:
            print("清空清单失败:", e, file=sys.stderr)
            return 2

    ts = int(time.time())
    verbose = not quiet
    ok = 0
    for i in range(1, count + 1):
        username = _username_for_index(ts, i)
        phone = _random_phone()
        lat, lon, address = _random_geo_address()
        payload = {
            "username": username,
            "nickname": f"脚本注册{i:04d}",
            "password": FIXED_PASSWORD,
            "email": f"{username}@autotest.example.com",
            "phone": phone,
            "latitude": lat,
            "longitude": lon,
            "address": address,
        }
        try:
            data = register_one(base_url, payload, verbose)
            ok += 1
            uname = data.get("username") or username
            uid = data.get("userId")
            try:
                _append_registered_user(manifest, str(uname), uid)
            except OSError as e:
                print(f"警告: 写入清单失败 ({manifest}): {e}", file=sys.stderr)
            if quiet:
                print(f"[{i}/{count}] OK userId={uid} username={uname}")
            else:
                print(f"[{i}/{count}] 注册成功:", json.dumps(data, ensure_ascii=False))
        except Exception as e:
            print(f"[{i}/{count}] 失败: {e}", file=sys.stderr)
            if verbose:
                print("  payload username/phone:", username, phone, file=sys.stderr)
            return 1

    if not quiet:
        print(
            f"完成：成功注册 {ok} 人，密码均为「{FIXED_PASSWORD}」（仅测试环境使用）。"
            f"\n清单已追加写入: {manifest.resolve()}"
        )
    return 0


# =============================================================================
# 运行参数：只改这里，不要依赖命令行参数。
# =============================================================================
CONFIG = {
    "base_url": "http://localhost:8080",
    "count": 500,
    "quiet": False,
    # True：运行前删除用户清单文件（路径见 users_manifest 或默认）
    "reset_manifest": False,
    # 清单路径，空则 scripts/_test_registered_users.jsonl
    "users_manifest": "",
}


if __name__ == "__main__":
    raise SystemExit(main(CONFIG))
