#!/usr/bin/env python3
"""
微信公众号文章全自动发布脚本（修复版）
Features:
- 自动生成摘要
- 自动生成封面图
- 自动上传封面到微信素材库
- 自动发布到草稿箱
"""
import argparse
import base64
import io
import os
import sys
import tempfile
from pathlib import Path

# 确保使用正确的 Python 路径
SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR))

# 导入依赖模块
try:
    from generate_summary import generate_summary
    from generate_cover import create_cover_image
    from wechat_api import (
        load_env_file, 
        get_api_key,
        parse_markdown_for_wechat,
        publish_article
    )
except ImportError as e:
    print(f"❌ 导入错误: {e}")
    print(f"Python: {sys.executable}")
    print(f"PATH: {sys.path}")
    sys.exit(1)


def compress_and_upload_cover(image_path: str, max_size_kb: int = 20) -> str:
    """
    压缩封面图并转换为 base64，确保不超过大小限制
    
    Args:
        image_path: 原始图片路径
        max_size_kb: 最大允许大小（KB）
    
    Returns:
        base64 data URI 字符串
    """
    from PIL import Image
    
    print(f"  压缩并转换封面图...")
    
    # 打开图片
    with Image.open(image_path) as img:
        # 转换为 RGB（如果是 RGBA）
        if img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')
        
        # 限制最大尺寸（微信建议 900x500）
        max_width = 900
        max_height = 500
        
        if img.width > max_width or img.height > max_height:
            # 按比例缩放
            ratio = min(max_width / img.width, max_height / img.height)
            new_size = (int(img.width * ratio), int(img.height * ratio))
            img = img.resize(new_size, Image.Resampling.LANCZOS)
            print(f"    调整尺寸: {img.width}x{img.height}")
        
        # 尝试不同的压缩质量，直到大小符合要求
        quality = 85
        while quality > 20:
            buffer = io.BytesIO()
            img.save(buffer, format='JPEG', quality=quality, optimize=True)
            size_kb = len(buffer.getvalue()) / 1024
            
            if size_kb <= max_size_kb:
                print(f"    压缩后大小: {size_kb:.1f}KB (quality={quality})")
                break
            
            quality -= 10
        else:
            # 如果质量降到20还是太大，继续降低分辨率
            print(f"    警告: 即使质量=20仍超过限制，将进一步缩小尺寸")
            img = img.resize((img.width // 2, img.height // 2), Image.Resampling.LANCZOS)
            buffer = io.BytesIO()
            img.save(buffer, format='JPEG', quality=70, optimize=True)
            size_kb = len(buffer.getvalue()) / 1024
            print(f"    最终大小: {size_kb:.1f}KB")
        
        # 转换为 base64
        buffer.seek(0)
        b64_data = base64.b64encode(buffer.read()).decode('utf-8')
        data_uri = f"data:image/jpeg;base64,{b64_data}"
        
        print(f"  ✓ 封面已转换 ({len(data_uri)//1024}KB)")
        return data_uri


def publish_auto(
    markdown_file: str,
    appid: str,
    summary: str = None,
    cover_url: str = None,
    auto_generate_summary: bool = True,
    auto_generate_cover: bool = True
) -> dict:
    """
    全自动发布流程（修复版）
    """
    print("=" * 60)
    print("🚀 微信公众号文章全自动发布")
    print("=" * 60)
    
    # 加载环境变量
    load_env_file()
    
    markdown_path = Path(markdown_file)
    if not markdown_path.exists():
        raise FileNotFoundError(f"Markdown文件未找到: {markdown_file}")
    
    # 读取文章内容
    with open(markdown_path, 'r', encoding='utf-8') as f:
        markdown_content = f.read()
    
    # 解析 markdown 获取标题
    parsed = parse_markdown_for_wechat(markdown_file)
    title = parsed["title"]
    content = parsed["content"]
    
    print(f"\n📄 文章标题: {title}")
    print(f"   内容长度: {len(content)} 字符")
    
    # Step 1: 生成摘要
    if summary is None and auto_generate_summary:
        print("\n[1/4] 📝 生成摘要...")
        summary = generate_summary(markdown_content)
        print(f"  ✓ {summary}")
        print(f"   字数: {len(summary)}")
    elif summary:
        print(f"\n[1/4] 📝 使用自定义摘要: {summary[:50]}...")
    
    # Step 2: 生成封面图
    temp_cover_path = None
    if cover_url is None and auto_generate_cover:
        print("\n[2/4] 🎨 生成封面图...")
        
        # 提取标题前20字
        short_title = title[:20] if len(title) > 20 else title
        
        # 创建临时目录
        temp_dir = tempfile.mkdtemp(prefix="wechat_cover_")
        temp_cover_path = os.path.join(temp_dir, "cover.png")
        
        try:
            create_cover_image(
                title=short_title,
                subtitle="AI协作新范式",
                output_path=temp_cover_path
            )
            print(f"  ✓ 封面图生成: {temp_cover_path}")
        except Exception as e:
            print(f"  ⚠ 封面生成失败: {e}")
            temp_cover_path = None
    
    # Step 3: 处理封面图（上传到微信或转base64）
    if cover_url is None and temp_cover_path and os.path.exists(temp_cover_path):
        print("\n[3/4] ☁️  处理封面图...")
        try:
            # 压缩并转换封面图
            cover_url = compress_and_upload_cover(temp_cover_path, max_size_kb=20)
        except Exception as e:
            print(f"  ⚠ 封面上传失败: {e}")
            print("  将继续发布，但无封面图")
            cover_url = None
    elif cover_url:
        print(f"\n[3/4] ☁️  使用自定义封面: {cover_url[:60]}...")
    
    # Step 4: 发布文章
    print("\n[4/4] 📤 发布到微信公众号...")
    
    result = publish_article(
        wechat_appid=appid,
        title=title,
        content=content,
        summary=summary,
        cover_image=cover_url,
        content_format="markdown",
        article_type="news"
    )
    
    # 清理临时文件
    if temp_cover_path and os.path.exists(temp_cover_path):
        try:
            os.remove(temp_cover_path)
            os.rmdir(os.path.dirname(temp_cover_path))
        except:
            pass
    
    return result


def main():
    parser = argparse.ArgumentParser(
        description='微信公众号文章全自动发布（修复版）',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 全自动模式（推荐）
  uv run python publish_auto.py article.md --appid wx123456
  
  # 使用自定义摘要
  uv run python publish_auto.py article.md --appid wx123456 --summary "自定义摘要"
  
  # 跳过封面生成
  uv run python publish_auto.py article.md --appid wx123456 --no-cover
        """
    )
    
    parser.add_argument('markdown', help='Markdown 文件路径')
    parser.add_argument('--appid', required=True, help='微信公众号 AppID')
    parser.add_argument('--summary', help='自定义摘要（不指定则自动生成）')
    parser.add_argument('--cover-url', help='自定义封面图 URL（不指定则自动生成）')
    parser.add_argument('--no-summary', action='store_true', help='不自动生成摘要')
    parser.add_argument('--no-cover', action='store_true', help='不自动生成封面')
    
    args = parser.parse_args()
    
    try:
        result = publish_auto(
            markdown_file=args.markdown,
            appid=args.appid,
            summary=args.summary,
            cover_url=args.cover_url,
            auto_generate_summary=not args.no_summary,
            auto_generate_cover=not args.no_cover
        )
        
        if result.get("success"):
            print("\n" + "=" * 60)
            print("✅ 发布成功！")
            print("=" * 60)
            print(f"📌 Publication ID: {result['data']['publicationId']}")
            print(f"📌 Material ID: {result['data']['materialId']}")
            print(f"\n📱 请登录微信公众平台查看草稿箱并发布")
            print(f"   https://mp.weixin.qq.com")
        else:
            error_msg = result.get('error', 'Unknown error')
            print(f"\n" + "=" * 60)
            print(f"❌ 发布失败: {error_msg}")
            print("=" * 60)
            sys.exit(1)
            
    except Exception as e:
        print(f"\n" + "=" * 60)
        print(f"❌ 错误: {e}")
        print("=" * 60)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
