# WeChat Article Publisher Skill

全自动发布 Markdown/HTML 文章到微信公众号草稿箱。

## ✨ 核心功能

- **全自动发布** - 从 Markdown 到公众号草稿只需一条命令
- **AI 摘要生成** - 自动提取文章要点生成摘要
- **AI 封面生成** - 根据文章内容自动生成精美封面图
- **图片自动压缩** - 智能压缩确保符合微信 20KB 限制
- **CDN-free** - 使用 base64 data URI 上传封面，无需外部 CDN

## 🚀 快速开始

### 1. 克隆仓库

```bash
git clone https://github.com/leether/wechat-article-publisher-skill.git
cd wechat-article-publisher-skill
```

### 2. 一键安装

```bash
./setup.sh
```

这会：
- 自动安装 `uv`（如果未安装）
- 创建隔离的 Python 3.12 环境
- 安装 Pillow、requests 等依赖
- 创建便捷的命令行工具

### 3. 配置 API Key

```bash
cp .env.example .env
# 编辑 .env 文件，添加你的 WECHAT_API_KEY
```

获取 API Key：
1. 访问 https://wx.limyai.com
2. 扫码授权你的公众号
3. 复制页面显示的 API Key

### 4. 发布文章

```bash
./wechat-publish article.md --appid wx123456789
```

## 📖 使用指南

### 基本用法

```bash
# 全自动模式：自动生成摘要和封面
./wechat-publish article.md --appid wx123456789

# 指定自定义摘要
./wechat-publish article.md --appid wx123456789 --summary "这是自定义摘要"

# 使用自定义封面图 URL
./wechat-publish article.md --appid wx123456789 --cover-url "https://example.com/cover.jpg"

# 不生成摘要和封面（纯发布）
./wechat-publish article.md --appid wx123456789 --no-summary --no-cover
```

### Markdown 格式要求

```markdown
# 文章标题（必须，第一个 H1）

这里是文章内容...
支持 **粗体**、*斜体*、代码块等。

## 小标题

更多内容...
```

### 环境变量

| 变量名 | 说明 | 必需 |
|--------|------|------|
| `WECHAT_API_KEY` | 微信 API Key | 是 |
| `API_BASE` | API 基础 URL | 否，默认 `https://wx.limyai.com` |

## 🏗️ 项目结构

```
wechat-article-publisher/
├── scripts/
│   ├── publish_auto.py      # 全自动发布主脚本
│   ├── generate_summary.py  # AI 摘要生成
│   ├── generate_cover.py    # AI 封面生成
│   └── wechat_api.py        # 微信 API 封装
├── setup.sh                 # 一键安装脚本
├── pyproject.toml           # Python 依赖配置
├── .env.example             # 环境变量模板
└── README.md                # 本文档
```

## 🔧 进阶配置

### 使用 uv 直接运行

```bash
# 进入 skill 目录
cd ~/.claude/skills/wechat-article-publisher

# 使用 uv 运行
uv run python scripts/publish_auto.py article.md --appid wx123456789
```

### 添加到 PATH

```bash
# 添加到 ~/.bashrc 或 ~/.zshrc
export PATH="$HOME/.claude/skills/wechat-article-publisher:$PATH"

# 然后可以直接使用
wechat-publish article.md --appid wx123456789
```

## 🐛 故障排查

### Pillow 导入错误

```bash
# 重新安装依赖
rm -rf .venv
./setup.sh
```

### API Key 无效

- 确认 `.env` 文件存在且包含 `WECHAT_API_KEY`
- 访问 https://wx.limyai.com 重新获取 Key
- 检查公众号授权状态

### 封面上传失败

- 检查网络连接
- 查看错误日志中的具体信息
- 尝试使用 `--no-cover` 跳过封面生成

## 📝 更新日志

### v2.0.0
- ✨ 全自动发布：自动生成摘要和封面
- 🔧 图片自动压缩，符合微信 20KB 限制
- 🚀 使用 base64 data URI，移除 CDN 依赖
- 📦 使用 uv 进行依赖管理

### v1.0.0
- 🎉 初始版本：基础 Markdown 转公众号功能

## 📄 License

MIT License - 详见 [LICENSE](LICENSE) 文件
