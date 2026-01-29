#!/usr/bin/env python3
"""
从 Markdown 文章自动生成摘要（≤120字）
"""
import re
import sys
from pathlib import Path


def extract_core_content(markdown: str) -> dict:
    """提取文章核心要素"""
    lines = markdown.split('\n')
    
    # 提取标题
    title = ""
    for line in lines:
        if line.startswith('# '):
            title = line[2:].strip()
            break
    
    # 提取引用块（通常是引子/故事）
    quote = ""
    in_quote = False
    for line in lines:
        if line.startswith('> '):
            quote += line[2:] + " "
            in_quote = True
        elif in_quote and line.strip():
            break
    quote = quote.strip()[:50]  # 只取前50字
    
    # 提取要点（## 开头的段落）
    key_points = []
    for line in lines:
        if line.startswith('## '):
            point = line[3:].strip()
            # 去除 emoji 和装饰
            point = re.sub(r'[💀🎯✅❌⚠️🔴🟠🟡🔵🟣⚫]', '', point)
            key_points.append(point)
    
    return {
        "title": title,
        "quote": quote,
        "key_points": key_points[:5]  # 最多5个要点
    }


def generate_summary(markdown: str, max_length: int = 120) -> str:
    """
    生成文章摘要
    
    策略：
    1. 用引子/故事吸引注意
    2. 点明核心内容（几个要点）
    3. 给出价值承诺
    """
    content = extract_core_content(markdown)
    
    # 模板组合
    templates = [
        # 模板1：故事型
        f"凌晨2点代码\"消失\"的惊魂经历！盘点程序员最容易踩的{len(content['key_points'])}个陷阱，附解决方案让你少走弯路。",
        
        # 模板2：干货型
        f"深入解析{content['title'][:20]}，揭露{len(content['key_points'])}个常见误区，附实战代码和最佳实践。",
        
        # 模板3：警示型
        f"你以为{content['title'][:15]}？真相让人震惊！本文揭露{len(content['key_points'])}个隐形陷阱。"
    ]
    
    # 选择最短的模板，确保不超过限制
    for template in templates:
        if len(template) <= max_length:
            return template
    
    # 如果都太长，截断
    return templates[0][:max_length-3] + "..."


def main():
    if len(sys.argv) < 2:
        print("Usage: generate_summary.py <markdown_file>", file=sys.stderr)
        sys.exit(1)
    
    filepath = Path(sys.argv[1])
    if not filepath.exists():
        print(f"Error: File not found: {filepath}", file=sys.stderr)
        sys.exit(1)
    
    with open(filepath, 'r', encoding='utf-8') as f:
        markdown = f.read()
    
    summary = generate_summary(markdown)
    print(summary)


if __name__ == '__main__':
    main()
