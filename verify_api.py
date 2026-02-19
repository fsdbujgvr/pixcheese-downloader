"""
PixCheese API 端点验证工具
用法: python verify_api.py [图库链接]
验证三个关键 API 端点是否可用，并打印返回数据摘要。
"""

import sys
import re
import requests

API = "https://preview-api.pixcheese.com"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Content-Type": "application/json",
    "Origin": "https://v.pixcheese.com",
    "Referer": "https://v.pixcheese.com/",
}


def extract_share_key(url_or_key: str) -> str:
    """从 URL 中提取 share_key"""
    m = re.search(r"pixcheese\.com/s/([A-Za-z0-9]+)", url_or_key)
    if m:
        return m.group(1)
    return url_or_key.strip().rstrip("/")


def verify(share_key: str):
    print(f"share_key: {share_key}\n")

    # ---- Endpoint 1 ----
    print("=" * 55)
    print("Endpoint 1: /v1/share/project/info")
    print("=" * 55)
    try:
        r1 = requests.post(
            f"{API}/v1/share/project/info",
            headers=HEADERS,
            json={"share_key": share_key, "nwmk": 0},
            timeout=10,
        )
        d1 = r1.json()
        if d1.get("code") != 0:
            print(f"  [FAIL] 失败  code={d1.get('code')}")
            return
        project_id = d1["data"]["project_id"]
        project_name = d1["data"].get("project_name", "")
        print(f"  [OK] 可用  project_id={project_id}  name={project_name}")
    except Exception as e:
        print(f"  [FAIL] 请求异常: {e}")
        return

    # ---- Endpoint 2 ----
    print(f"\n{'=' * 55}")
    print("Endpoint 2: /v1/share/img_class/list")
    print("=" * 55)
    try:
        r2 = requests.post(
            f"{API}/v1/share/img_class/list",
            headers=HEADERS,
            json={"project_id": project_id, "share_password": ""},
            timeout=10,
        )
        d2 = r2.json()
        if d2.get("code") != 0:
            print(f"  [FAIL] 失败  code={d2.get('code')}")
            return
        classes = d2["data"]["list"]
        class_id = classes[0]["class_id"]
        print(f"  [OK] 可用  共 {len(classes)} 个分类, 首个 class_id={class_id}")
    except Exception as e:
        print(f"  [FAIL] 请求异常: {e}")
        return

    # ---- Endpoint 3 ----
    print(f"\n{'=' * 55}")
    print("Endpoint 3: /v1/share/new_list")
    print("=" * 55)
    try:
        r3 = requests.post(
            f"{API}/v1/share/new_list",
            headers=HEADERS,
            json={
                "project_id": project_id,
                "share_password": "",
                "class_id": class_id,
                "page": 1,
                "page_size": 3,
                "order_type": 1,
                "search_key": [],
            },
            timeout=10,
        )
        d3 = r3.json()
        if d3.get("code") != 0:
            print(f"  [FAIL] 失败  code={d3.get('code')}")
            return
        total = d3["data"]["total"]
        photos = d3["data"]["list"]
        print(f"  [OK] 可用  共 {total} 张照片")
        for i, p in enumerate(photos):
            print(f"     [{i+1}] {p['file_name']}  {p['img_width']}x{p['img_height']}  {p['file_size']/1024/1024:.1f}MB")
    except Exception as e:
        print(f"  [FAIL] 请求异常: {e}")
        return

    print(f"\n{'=' * 55}")
    print("全部端点验证通过 [OK]")
    print("=" * 55)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        url_input = sys.argv[1]
    else:
        url_input = input("请输入图库链接: ").strip()
    verify(extract_share_key(url_input))
