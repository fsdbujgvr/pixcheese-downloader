"""
PixCheese 原图批量下载脚本
用法: python download_all.py [图库链接]
示例: python download_all.py https://v.pixcheese.com/s/xxxxxxxxx
"""

import os
import sys
import re
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

# ===== 配置 =====
SAVE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "downloads")
PAGE_SIZE = 200        # 每页请求数量（API 最大 200）
MAX_WORKERS = 8        # 并发下载线程数
# =================


def extract_share_key(url_or_key: str) -> str:
    """从 URL 中提取 share_key，也支持直接传入 share_key"""
    # 匹配 https://v.pixcheese.com/s/XXXXX 格式
    m = re.search(r"pixcheese\.com/s/([A-Za-z0-9]+)", url_or_key)
    if m:
        return m.group(1)
    # 如果没有匹配到 URL 格式，当作直接输入的 share_key
    return url_or_key.strip().rstrip("/")

API = "https://preview-api.pixcheese.com"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Content-Type": "application/json",
    "Origin": "https://v.pixcheese.com",
    "Referer": "https://v.pixcheese.com/",
}


def api_post(path: str, body: dict) -> dict:
    """调用 PixCheese API 并返回 JSON"""
    r = requests.post(f"{API}{path}", headers=HEADERS, json=body, timeout=15)
    r.raise_for_status()
    data = r.json()
    if data.get("code") != 0:
        raise RuntimeError(f"API error: {data}")
    return data["data"]


def get_project_id(share_key: str) -> int:
    """Step 1: share_key → project_id"""
    data = api_post("/v1/share/project/info", {"share_key": share_key, "nwmk": 0})
    return data["project_id"]


def get_class_ids(project_id: int) -> list:
    """Step 2: project_id → class_id 列表"""
    data = api_post("/v1/share/img_class/list", {
        "project_id": project_id, "share_password": ""
    })
    return [c["class_id"] for c in data["list"]]


def get_photo_list(project_id: int, class_id: int) -> list:
    """Step 3: 分页获取全部照片信息"""
    all_photos = []
    page = 1
    while True:
        data = api_post("/v1/share/new_list", {
            "project_id": project_id,
            "share_password": "",
            "class_id": class_id,
            "page": page,
            "page_size": PAGE_SIZE,
            "order_type": 1,
            "search_key": [],
        })
        photos = data["list"]
        all_photos.extend(photos)
        total = data["total"]
        print(f"  已获取 {len(all_photos)}/{total} 张照片信息 (page {page})")
        if len(all_photos) >= total or not photos:
            break
        page += 1
    return all_photos


def download_one(photo: dict, save_dir: str) -> str:
    """下载单张原图，返回文件名"""
    file_name = photo["file_name"]
    file_uri = photo["file_uri"]      # 原图链接（带 Signature）
    save_path = os.path.join(save_dir, file_name)

    # 同名文件已存在则跳过
    if os.path.exists(save_path):
        return f"[跳过] {file_name}"

    r = requests.get(file_uri, timeout=60)
    r.raise_for_status()
    with open(save_path, "wb") as f:
        f.write(r.content)
    size_mb = len(r.content) / 1024 / 1024
    return f"[完成] {file_name}  ({size_mb:.1f} MB)"


def main():
    # 获取图库链接
    if len(sys.argv) > 1:
        url_input = sys.argv[1]
    else:
        url_input = input("请输入图库链接 (例: https://v.pixcheese.com/s/xxxxxxxxx): ").strip()

    share_key = extract_share_key(url_input)
    print(f"share_key: {share_key}\n")

    # 1. 获取 project_id
    print(f"[1/3] 获取项目信息 ...")
    project_id = get_project_id(share_key)
    print(f"  project_id = {project_id}")

    # 2. 获取分类
    print(f"\n[2/3] 获取分类列表 ...")
    class_ids = get_class_ids(project_id)
    print(f"  共 {len(class_ids)} 个分类: {class_ids}")

    # 3. 获取全部照片链接
    print(f"\n[3/3] 获取照片列表 ...")
    all_photos = []
    for cid in class_ids:
        photos = get_photo_list(project_id, cid)
        all_photos.extend(photos)
    print(f"\n共获取 {len(all_photos)} 张原图链接")

    # 4. 批量下载
    os.makedirs(SAVE_DIR, exist_ok=True)
    print(f"\n开始下载到: {SAVE_DIR}")
    print(f"并发线程数: {MAX_WORKERS}\n")

    done_count = 0
    fail_count = 0

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futures = {
            pool.submit(download_one, photo, SAVE_DIR): photo
            for photo in all_photos
        }
        for future in as_completed(futures):
            done_count += 1
            try:
                msg = future.result()
                print(f"  ({done_count}/{len(all_photos)}) {msg}")
            except Exception as e:
                fail_count += 1
                photo = futures[future]
                print(f"  ({done_count}/{len(all_photos)}) [失败] {photo['file_name']}: {e}")

    print(f"\n{'='*50}")
    print(f"下载完成！成功: {done_count - fail_count}, 失败: {fail_count}")
    print(f"保存目录: {SAVE_DIR}")


if __name__ == "__main__":
    main()
