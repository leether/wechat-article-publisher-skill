#!/usr/bin/env python3
"""
上传图片到 GitHub 图床，返回 jsDelivr CDN 链接
"""
import base64
import json
import os
import subprocess
import sys
from pathlib import Path
import urllib.request
import urllib.error


def get_github_token() -> str:
    """从环境变量或 gh cli 获取 GitHub token"""
    # 优先从环境变量获取
    token = os.environ.get('GITHUB_TOKEN')
    if token:
        return token
    
    # 尝试从 gh cli 获取
    try:
        result = subprocess.run(
            ['gh', 'auth', 'token'],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except:
        pass
    
    raise Exception("GitHub token not found. Please set GITHUB_TOKEN env var or login with 'gh auth login'")


def ensure_repo_exists(repo_name: str = "wechat-images", public: bool = True) -> str:
    """确保图床仓库存在"""
    try:
        # 检查仓库是否存在
        token = get_github_token()
        username = subprocess.run(
            ['gh', 'api', 'user', '-q', '.login'],
            capture_output=True,
            text=True
        ).stdout.strip()
        
        repo_full_name = f"{username}/{repo_name}"
        
        # 尝试访问仓库
        req = urllib.request.Request(
            f"https://api.github.com/repos/{repo_full_name}",
            headers={
                'Authorization': f'token {token}',
                'Accept': 'application/vnd.github.v3+json'
            }
        )
        
        try:
            urllib.request.urlopen(req, timeout=10)
            return repo_full_name
        except urllib.error.HTTPError as e:
            if e.code == 404:
                # 仓库不存在，创建
                print(f"Creating repository {repo_name}...")
                create_data = json.dumps({
                    'name': repo_name,
                    'description': '微信公众号文章图片存储',
                    'private': not public,
                    'auto_init': True
                }).encode()
                
                create_req = urllib.request.Request(
                    'https://api.github.com/user/repos',
                    data=create_data,
                    headers={
                        'Authorization': f'token {token}',
                        'Accept': 'application/vnd.github.v3+json',
                        'Content-Type': 'application/json'
                    }
                )
                
                urllib.request.urlopen(create_req, timeout=10)
                return repo_full_name
            else:
                raise
                
    except Exception as e:
        raise Exception(f"Failed to ensure repo exists: {e}")


def upload_image(
    image_path: str,
    repo_name: str = "wechat-images",
    branch: str = "main"
) -> str:
    """
    上传图片到 GitHub 并返回 CDN 链接
    
    Args:
        image_path: 本地图片路径
        repo_name: 仓库名
        branch: 分支名
    
    Returns:
        jsDelivr CDN URL
    """
    image_path = Path(image_path)
    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")
    
    # 确保仓库存在
    repo_full_name = ensure_repo_exists(repo_name)
    
    # 读取图片并编码
    with open(image_path, 'rb') as f:
        content = base64.b64encode(f.read()).decode()
    
    filename = image_path.name
    token = get_github_token()
    
    # 检查文件是否已存在
    try:
        check_req = urllib.request.Request(
            f"https://api.github.com/repos/{repo_full_name}/contents/{filename}?ref={branch}",
            headers={
                'Authorization': f'token {token}',
                'Accept': 'application/vnd.github.v3+json'
            }
        )
        response = urllib.request.urlopen(check_req, timeout=10)
        existing = json.loads(response.read())
        sha = existing['sha']
        
        # 文件存在，更新
        print(f"Updating existing file: {filename}")
        data = json.dumps({
            'message': f'Update {filename}',
            'content': content,
            'sha': sha,
            'branch': branch
        }).encode()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            # 文件不存在，创建
            print(f"Creating new file: {filename}")
            data = json.dumps({
                'message': f'Add {filename}',
                'content': content,
                'branch': branch
            }).encode()
        else:
            raise
    
    # 上传文件
    upload_req = urllib.request.Request(
        f"https://api.github.com/repos/{repo_full_name}/contents/{filename}",
        data=data,
        headers={
            'Authorization': f'token {token}',
            'Accept': 'application/vnd.github.v3+json',
            'Content-Type': 'application/json'
        }
    )
    
    urllib.request.urlopen(upload_req, timeout=30)
    
    # 返回 CDN 链接
    username = repo_full_name.split('/')[0]
    cdn_url = f"https://cdn.jsdelivr.net/gh/{username}/{repo_name}/{filename}"
    
    return cdn_url


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Upload image to GitHub and get CDN link')
    parser.add_argument('image', help='Path to image file')
    parser.add_argument('--repo', default='wechat-images', help='Repository name')
    parser.add_argument('--branch', default='main', help='Branch name')
    
    args = parser.parse_args()
    
    try:
        url = upload_image(args.image, args.repo, args.branch)
        print(url)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
