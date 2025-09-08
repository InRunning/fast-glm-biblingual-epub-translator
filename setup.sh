#!/bin/bash

# EPUB双语翻译工具安装脚本

set -e

echo "🚀 开始安装EPUB双语翻译工具..."

# 检查Python版本
python_version=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
required_version="3.8"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Python版本要求: >= $required_version，当前版本: $python_version"
    exit 1
fi

echo "✅ Python版本检查通过: $python_version"

# 创建虚拟环境
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
echo "🔧 激活虚拟环境..."
source venv/bin/activate

# 升级pip
echo "📈 升级pip..."
pip install --upgrade pip

# 安装依赖
echo "📚 安装依赖包..."
pip install -r requirements.txt

# 创建缓存目录
echo "📂 创建缓存目录..."
mkdir -p .cache

# 设置执行权限
echo "🔐 设置执行权限..."
chmod +x epub_translator.py

echo "✅ 安装完成！"
echo ""
echo "📖 使用方法："
echo "  source venv/bin/activate"
echo "  python epub_translator.py book.epub -o book_bilingual.epub"
echo ""
echo "🔑 请确保设置GLM API密钥："
echo "  export GLM_API_KEYS='your_key1,your_key2'"
echo "  或在config.yaml中配置"
echo ""
echo "📋 更多帮助："
echo "  python epub_translator.py --help"