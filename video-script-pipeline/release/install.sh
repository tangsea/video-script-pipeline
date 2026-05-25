#!/bin/bash
set -e

# video-script-pipeline 安装脚本
# 用法: curl -fsSL https://.../install.sh | bash

SKILL_NAME="video-script-pipeline"
SKILL_DIR="${OPENCLAW_SKILLS_DIR:-$HOME/.openclaw/workspace/skills/$SKILL_NAME}"

echo "🛣️  安装 video-script-pipeline Skill..."

# 检测依赖
check_dep() {
    if command -v "$1" &>/dev/null; then
        echo "  ✅ $1 $(eval "$2" 2>/dev/null || echo '已安装')"
    else
        echo "  ⚠️  缺少 $1 — 请安装: $3"
    fi
}

check_dep "ffmpeg" "ffmpeg -version | head -1" "brew install ffmpeg"
check_dep "python3" "python3 --version" "brew install python"
check_dep "pip3" "pip3 --version" "python3 -m ensurepip"

if python3 -c "import requests" &>/dev/null; then
    echo "  ✅ Python requests 库 已安装"
else
    echo "  ⚠️  缺少 requests 库 — 安装中..."
    pip3 install requests --quiet
    echo "  ✅ requests 已安装"
fi

mkdir -p "$SKILL_DIR"

# 脚本所在目录（包可能同目录或从stdin来）
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
if [ -f "$SCRIPT_DIR/video-script-pipeline.tar.gz" ]; then
    echo "📦 解压包中..."
    tar xzf "$SCRIPT_DIR/video-script-pipeline.tar.gz" -C "$(dirname "$SKILL_DIR")"
else
    echo "📦 从 stdin 解压..."
    tar xz -C "$(dirname "$SKILL_DIR")"
fi

echo "✅ 安装完成: $SKILL_DIR"
echo ""
echo "📋 使用方式：告诉你的 AI 助手："
echo '     "帮我做一条[主题]短视频"'
echo ""
echo "🔑 可灵配置：export KLING_API_KEY='你的Key'"
echo "   export KLING_SECRET_KEY='你的Secret'"
