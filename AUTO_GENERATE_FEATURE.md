# 自动生成功能（简化版）

本分支添加了自动生成摘要和封面的功能，使用**程序化生成**（非AI），完全免费。

## 新增功能

### 1. 自动生成摘要 (generate_summary.py)
- 从文章提取核心内容
- 生成 ≤120 字的简介
- 支持中文

### 2. 程序化生成封面 (generate_cover.py)
- 使用 Pillow 生成 900x383 封面
- 深色渐变背景
- 代码符号装饰
- 完全免费，无需AI API

### 3. 自动上传图床 (upload_to_github.py)
- 上传到 GitHub 公开仓库
- 返回 jsDelivr CDN 链接
- 国内访问加速

### 4. 一键发布 (publish_full.py)
- 整合以上所有功能
- 一行命令完成全部操作

## 使用方式

```bash
# 一键全自动发布
python skills/wechat-article-publisher/scripts/publish_full.py article.md --appid wx123456

# 只生成摘要
python skills/wechat-article-publisher/scripts/generate_summary.py article.md

# 只生成封面
python skills/wechat-article-publisher/scripts/generate_cover.py --title "标题" --output cover.png
```

## 依赖

```bash
pip install Pillow
```

## 封面效果

- 尺寸：900x383（微信推荐）
- 风格：深色编程主题
- 特点：快速生成、完全免费、无需联网（除上传外）

## 与AI方案对比

| 维度 | 本方案（程序化） | AI方案 |
|------|----------------|--------|
| 成本 | 免费 | 约$0.1/张 |
| 速度 | 秒级 | 10-30秒 |
| 独特性 | 模板化 | 每次不同 |
| 离线可用 | ✅ | ❌ |

适合：快速发布、批量处理、预算有限的场景
