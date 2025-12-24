#!/bin/bash

echo "=== Ollama Web Interface 启动脚本 ==="

# 检查 Python 是否安装
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 未安装，请先安装 Python 3.10 或更高版本"
    exit 1
fi

# 检查 Ollama 是否安装
if ! command -v ollama &> /dev/null; then
    echo "❌ Ollama 未安装，请先安装 Ollama"
    echo "安装地址：https://ollama.com/download"
    exit 1
fi

# 检查 Ollama 服务是否运行
if ! curl -s http://localhost:11434/api/tags > /dev/null; then
    echo "⚠️  Ollama 服务未运行，正在启动..."
    ollama serve &
    sleep 5
fi

# 安装依赖
if [ ! -d ".venv" ]; then
    echo "📦 安装项目依赖..."
    python3 -m pip install -r requirements.txt
fi

# 启动应用
echo "🚀 启动 Ollama Web Interface..."
echo "应用将在 http://localhost:8000 启动"
echo "按 Ctrl+C 停止服务"

python3 main.py