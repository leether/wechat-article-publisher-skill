#!/usr/bin/env python3
"""
生成微信公众号封面图（900x383 像素）
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def create_cover_image(
    title: str = "Git 的 5 个隐形陷阱",
    subtitle: str = "程序员深夜踩坑实录",
    hint: str = "💀 你以为代码提交了就很安全？",
    output_path: str = "cover_image.png",
    width: int = 900,
    height: int = 383
) -> str:
    """
    创建封面图
    
    Args:
        title: 主标题
        subtitle: 副标题
        hint: 底部提示语
        output_path: 输出路径
        width: 宽度（默认900，微信推荐）
        height: 高度（默认383，微信推荐）
    """
    # 创建画布
    img = Image.new('RGB', (width, height), color='#1a1a2e')
    draw = ImageDraw.Draw(img)
    
    # 绘制渐变背景
    for y in range(height):
        r = int(26 + (y / height) * 20)
        g = int(26 + (y / height) * 15)
        b = int(46 + (y / height) * 30)
        draw.line([(0, y), (width, y)], fill=(r, g, b))
    
    # 尝试加载字体
    font_paths = [
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        "C:/Windows/Fonts/simhei.ttf",
    ]
    
    title_font = subtitle_font = small_font = None
    for font_path in font_paths:
        if Path(font_path).exists():
            try:
                title_font = ImageFont.truetype(font_path, 60)
                subtitle_font = ImageFont.truetype(font_path, 32)
                small_font = ImageFont.truetype(font_path, 24)
                break
            except:
                continue
    
    # 如果没有找到字体，使用默认字体
    if title_font is None:
        title_font = subtitle_font = small_font = ImageFont.load_default()
    
    # 添加装饰代码符号
    code_symbols = ["{ }", "< >", "[ ]", "git", "HEAD", "main", "v1.0.0"]
    symbol_positions = [
        (80, 80), (750, 100), (100, 280),
        (800, 260), (150, 150), (720, 180), (850, 320)
    ]
    
    for i, (symbol, pos) in enumerate(zip(code_symbols, symbol_positions)):
        color = (100 + i*20, 150 + i*10, 200)
        draw.text(pos, symbol, font=small_font, fill=color)
    
    # 绘制主标题（带阴影）
    title_bbox = draw.textbbox((0, 0), title, font=title_font)
    title_width = title_bbox[2] - title_bbox[0]
    title_x = (width - title_width) // 2
    title_y = 130
    
    draw.text((title_x+3, title_y+3), title, font=title_font, fill=(0, 0, 0))
    draw.text((title_x, title_y), title, font=title_font, fill='#ffd700')
    
    # 绘制副标题
    subtitle_bbox = draw.textbbox((0, 0), subtitle, font=subtitle_font)
    subtitle_width = subtitle_bbox[2] - subtitle_bbox[0]
    subtitle_x = (width - subtitle_width) // 2
    subtitle_y = 220
    draw.text((subtitle_x, subtitle_y), subtitle, font=subtitle_font, fill='#e0e0e0')
    
    # 绘制底部提示
    hint_bbox = draw.textbbox((0, 0), hint, font=small_font)
    hint_width = hint_bbox[2] - hint_bbox[0]
    hint_x = (width - hint_width) // 2
    hint_y = 310
    draw.text((hint_x, hint_y), hint, font=small_font, fill='#ff6b6b')
    
    # 保存图片
    img.save(output_path, "PNG")
    return output_path


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate WeChat cover image')
    parser.add_argument('--title', default='Git 的 5 个隐形陷阱', help='Main title')
    parser.add_argument('--subtitle', default='程序员深夜踩坑实录', help='Subtitle')
    parser.add_argument('--hint', default='💀 你以为代码提交了就很安全？', help='Bottom hint')
    parser.add_argument('--output', default='cover_image.png', help='Output path')
    
    args = parser.parse_args()
    
    output = create_cover_image(
        title=args.title,
        subtitle=args.subtitle,
        hint=args.hint,
        output_path=args.output
    )
    print(f"✓ Cover image generated: {output}")


if __name__ == '__main__':
    main()
