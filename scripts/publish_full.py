#!/usr/bin/env python3
"""
一键发布公众号文章完整流程：
1. 生成摘要
2. 生成封面图
3. 上传图床
4. 发布文章
"""
import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

# 添加脚本目录到路径
SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR))

from generate_summary import generate_summary
from generate_cover import create_cover_image
from upload_to_github import upload_image


def parse_markdown_file(filepath: str) -> dict:
    """解析 Markdown 文件，提取标题和内容"""
    from wechat_api import parse_markdown_for_wechat
    return parse_markdown_for_wechat(filepath)


def publish_to_wechat(
    markdown_file: str,
    appid: str,
    summary: str = None,
    cover_url: str = None,
    auto_generate_summary: bool = True,
    auto_generate_cover: bool = True
) -> dict:
    """
    完整发布流程
    
    Args:
        markdown_file: Markdown 文件路径
        appid: 微信公众号 AppID
        summary: 自定义摘要（可选，自动生成）
        cover_url: 自定义封面图 URL（可选，自动生成）
        auto_generate_summary: 是否自动生成摘要
        auto_generate_cover: 是否自动生成封面
    
    Returns:
        发布结果
    """
    import tempfile
    
    print("=" * 60)
    print("微信公众号文章一键发布")
    print("=" * 60)
    
    markdown_path = Path(markdown_file)
    if not markdown_path.exists():
        raise FileNotFoundError(f"Markdown file not found: {markdown_file}")
    
    # 读取文章内容
    with open(markdown_path, 'r', encoding='utf-8') as f:
        markdown_content = f.read()
    
    # Step 1: 生成摘要
    if summary is None and auto_generate_summary:
        print("\n[1/4] 生成摘要...")
        summary = generate_summary(markdown_content)
        print(f"  ✓ {summary}")
        print(f"  字数: {len(summary)}")
    elif summary:
        print(f"\n[1/4] 使用自定义摘要: {summary[:50]}...")
    
    # Step 2: 生成封面图
    temp_cover_path = None
    if cover_url is None and auto_generate_cover:
        print("\n[2/4] 生成封面图...")
        
        # 提取标题用于封面
        title_match = None
        for line in markdown_content.split('\n'):
            if line.startswith('# '):
                title = line[2:].strip()[:20]  # 取前20字
                break
        else:
            title = "文章标题"
        
        # 创建临时封面图
        temp_dir = tempfile.mkdtemp()
        temp_cover_path = os.path.join(temp_dir, "cover_image.png")
        
        create_cover_image(
            title=title,
            subtitle="精彩文章",
            output_path=temp_cover_path
        )
        print(f"  ✓ 封面图生成: {temp_cover_path}")
    
    # Step 3: 上传封面图到图床
    if cover_url is None and temp_cover_path:
        print("\n[3/4] 上传封面图到图床...")
        try:
            cover_url = upload_image(temp_cover_path)
            print(f"  ✓ CDN链接: {cover_url[:60]}...")
        except Exception as e:
            print(f"  ⚠ 上传失败: {e}")
            print("  将继续发布，但无封面图")
            cover_url = None
    
    # Step 4: 发布文章
    print("\n[4/4] 发布到微信公众号...")
    
    # 导入 wechat_api 的发布函数
    sys.path.insert(0, str(Path.home() / '.claude/skills/wechat-article-publisher/scripts'))
    from wechat_api import load_env_file, publish_article
    
    load_env_file()
    
    # 解析 markdown
    parsed = parse_markdown_for_wechat(markdown_file)
    
    result = publish_article(
        wechat_appid=appid,
        title=parsed["title"],
        content=parsed["content"],
        summary=summary,
        cover_image=cover_url,
        content_format="markdown",
        article_type="news"
    )
    
    # 清理临时文件
    if temp_cover_path and os.path.exists(temp_cover_path):
        os.remove(temp_cover_path)
        os.rmdir(os.path.dirname(temp_cover_path))
    
    return result


def main():
    parser = argparse.ArgumentParser(
        description='一键发布公众号文章（自动生成摘要和封面）',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 全自动模式（生成摘要、封面、上传、发布）
  python publish_full.py article.md --appid wx123456
  
  # 使用自定义摘要
  python publish_full.py article.md --appid wx123456 --summary "自定义摘要"
  
  # 使用自定义封面图URL
  python publish_full.py article.md --appid wx123456 --cover-url https://...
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
        result = publish_to_wechat(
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
            print(f"Publication ID: {result['data']['publicationId']}")
            print(f"Material ID: {result['data']['materialId']}")
            print(f"\n请登录微信公众平台查看草稿箱并发布")
        else:
            print(f"\n❌ 发布失败: {result.get('error', 'Unknown error')}")
            sys.exit(1)
            
    except Exception as e:
        print(f"\n❌ 错误: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
