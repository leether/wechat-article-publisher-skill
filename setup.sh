#!/bin/bash
# WeChat Article Publisher Skill 初始化脚本
# 自动创建隔离的Python环境并安装依赖

set -e

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$SKILL_DIR/.venv"
PYTHON_VERSION="3.12"

echo "🚀 WeChat Article Publisher Skill Setup"
echo "========================================"
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查Python版本要求
check_python() {
    if command -v python3 &> /dev/null; then
        PYTHON_CMD="python3"
    elif command -v python &> /dev/null; then
        PYTHON_CMD="python"
    else
        echo -e "${RED}❌ Error: Python is not installed${NC}"
        echo "Please install Python $PYTHON_VERSION or higher"
        exit 1
    fi
    
    PYTHON_VERSION_FULL=$($PYTHON_CMD --version 2>&1 | awk '{print $2}')
    echo "📍 Found Python: $PYTHON_VERSION_FULL"
}

# 安装uv（如果未安装）
install_uv() {
    if command -v uv &> /dev/null; then
        echo -e "${GREEN}✅ uv is already installed${NC}"
        uv --version
    else
        echo -e "${YELLOW}📦 Installing uv...${NC}"
        curl -LsSf https://astral.sh/uv/install.sh | sh
        
        # 添加到当前PATH
        export PATH="$HOME/.cargo/bin:$PATH"
        
        if command -v uv &> /dev/null; then
            echo -e "${GREEN}✅ uv installed successfully${NC}"
        else
            echo -e "${RED}❌ Failed to install uv${NC}"
            echo "Please install manually: https://github.com/astral-sh/uv"
            exit 1
        fi
    fi
}

# 创建虚拟环境
create_venv() {
    if [ -d "$VENV_DIR" ]; then
        echo -e "${YELLOW}⚠️  Virtual environment already exists at $VENV_DIR${NC}"
        read -p "Do you want to recreate it? (y/N): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            echo "🗑️  Removing existing environment..."
            rm -rf "$VENV_DIR"
        else
            echo "Using existing environment"
            return
        fi
    fi
    
    echo "📦 Creating virtual environment with Python $PYTHON_VERSION..."
    uv venv "$VENV_DIR" --python "$PYTHON_VERSION"
    
    echo -e "${GREEN}✅ Virtual environment created${NC}"
}

# 安装依赖
install_deps() {
    echo "📥 Installing dependencies..."
    
    if [ -f "$SKILL_DIR/pyproject.toml" ]; then
        echo "Using pyproject.toml"
        uv pip install -r "$SKILL_DIR/pyproject.toml" --python "$VENV_DIR/bin/python"
    elif [ -f "$SKILL_DIR/requirements.txt" ]; then
        echo "Using requirements.txt"
        uv pip install -r "$SKILL_DIR/requirements.txt" --python "$VENV_DIR/bin/python"
    else
        echo -e "${YELLOW}⚠️  No dependency file found, installing default packages${NC}"
        uv pip install Pillow requests --python "$VENV_DIR/bin/python"
    fi
    
    echo -e "${GREEN}✅ Dependencies installed${NC}"
}

# 创建wrapper脚本
create_wrappers() {
    echo "📝 Creating wrapper scripts..."
    
    # 主wrapper
    cat > "$SKILL_DIR/wechat-publish" << 'WRAPPER_EOF'
#!/bin/bash
# WeChat Article Publisher - Skill Wrapper
# This script ensures the correct Python environment is used

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="$SKILL_DIR/.venv/bin/python"

if [ ! -f "$PYTHON" ]; then
    echo "❌ Error: Python environment not found"
    echo "Please run: ./setup.sh"
    exit 1
fi

export PYTHONPATH="$SKILL_DIR:$PYTHONPATH"
exec "$PYTHON" "$SKILL_DIR/scripts/publish_auto.py" "$@"
WRAPPER_EOF

    chmod +x "$SKILL_DIR/wechat-publish"
    
    # 快速命令
    cat > "$SKILL_DIR/publish" << 'WRAPPER_EOF'
#!/bin/bash
# Alias for wechat-publish
"$(dirname "$0")/wechat-publish" "$@"
WRAPPER_EOF

    chmod +x "$SKILL_DIR/publish"
    
    echo -e "${GREEN}✅ Wrapper scripts created${NC}"
}

# 验证安装
verify_install() {
    echo ""
    echo "🔍 Verifying installation..."
    
    if [ ! -f "$VENV_DIR/bin/python" ]; then
        echo -e "${RED}❌ Python interpreter not found${NC}"
        exit 1
    fi
    
    # 检查关键包
    "$VENV_DIR/bin/python" -c "import PIL; print(f'Pillow: {PIL.__version__}')" 2>/dev/null || {
        echo -e "${RED}❌ Pillow not installed correctly${NC}"
        exit 1
    }
    
    "$VENV_DIR/bin/python" -c "import requests; print(f'Requests: {requests.__version__}')" 2>/dev/null || {
        echo -e "${RED}❌ Requests not installed correctly${NC}"
        exit 1
    }
    
    echo -e "${GREEN}✅ All checks passed${NC}"
}

# 显示使用信息
show_usage() {
    echo ""
    echo "========================================"
    echo -e "${GREEN}✅ Setup Complete!${NC}"
    echo "========================================"
    echo ""
    echo "Usage:"
    echo "  $SKILL_DIR/wechat-publish <markdown_file> --appid <appid>"
    echo ""
    echo "Examples:"
    echo "  # Publish with auto-generated summary and cover"
    echo "  ./wechat-publish article.md --appid wx123456789"
    echo ""
    echo "  # With custom summary"
    echo "  ./wechat-publish article.md --appid wx123456789 --summary \"Custom summary\""
    echo ""
    echo "  # Without auto-generated cover"
    echo "  ./wechat-publish article.md --appid wx123456789 --no-cover"
    echo ""
    echo "Environment:"
    echo "  Python: $VENV_DIR/bin/python"
    echo "  Packages: $(ls -1 "$VENV_DIR/lib/python"*/site-packages/ | wc -l) installed"
    echo ""
    echo "Configuration:"
    echo "  1. Copy .env.example to .env"
    echo "  2. Add your WECHAT_API_KEY to .env"
    echo "  3. Authorize your WeChat account at https://wx.limyai.com"
}

# 主流程
main() {
    check_python
    install_uv
    create_venv
    install_deps
    create_wrappers
    verify_install
    show_usage
    
    echo ""
    echo "💡 Tip: Add to your PATH for global access:"
    echo "  export PATH=\"$SKILL_DIR:\$PATH\""
}

main "$@"
