# 像素芝士（PixCheese） 图库下载工具

通过逆向 像素芝士（PixCheese） 分享页的 API 接口，批量下载图库中的所有原始图片。

## 原理

PixCheese 分享页是 Vue SPA，图片链接通过后端 API 动态下发。每个链接附带阿里云 OSS 预签名参数（`Expires`、`OSSAccessKeyId`、`Signature`），由服务端生成，有时效性。

脚本直接调用后端 API，无需浏览器，流程如下：

```
分享链接 → share_key → project_id → class_id → 照片列表（含签名URL） → 下载
```

## 文件说明

| 文件 | 功能 |
|------|------|
| `download_all.py` | 批量下载全部原图 |
| `verify_api.py` | 验证 API 端点是否可用 |
| `requirements.txt` | Python 依赖 |

## 快速开始

```bash
pip install -r requirements.txt

# 验证端点
python verify_api.py https://v.pixcheese.com/s/xxxxxxxxx

# 下载全部原图
python download_all.py https://v.pixcheese.com/s/xxxxxxxxx
```

将 `xxxxxxxxx` 替换为实际的分享码即可。图片保存在 `downloads/` 目录。

## API 端点

| # | 端点 | 方法 | 作用 |
|---|------|------|------|
| 1 | `/v1/share/project/info` | POST | share_key → project_id |
| 2 | `/v1/share/img_class/list` | POST | 获取分类列表 |
| 3 | `/v1/share/new_list` | POST | 分页获取照片列表（含签名URL） |

API 域名：`preview-api.pixcheese.com`
