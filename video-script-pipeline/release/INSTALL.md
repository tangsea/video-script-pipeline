# video-script-pipeline 安装指南

短视频脚本优化→分镜提示词→AI视频生成→本地合成 全流程 Skill

## 安装

### 方式一：install.sh（推荐）

```bash
chmod +x install.sh
./install.sh
```

### 方式二：手动解压

```bash
tar xzf video-script-pipeline.tar.gz -C ~/.openclaw/workspace/skills/
```

验证安装：

```bash
ls ~/.openclaw/workspace/skills/video-script-pipeline/
# SKILL.md  scripts/  references/
```

### 方式三：从 GitHub 直装

```bash
curl -fsSL https://raw.githubusercontent.com/[你的仓库]/main/release/install.sh | bash
```

或通过 zip：

```bash
# 解压 zip 到 skills 目录
unzip video-script-pipeline.zip -d ~/.openclaw/workspace/skills/
```

## 前置依赖

| 工具 | 用途 | 安装命令 |
|------|------|----------|
| ffmpeg | 视频合成 | `brew install ffmpeg` / `apt install ffmpeg` |
| Python 3 | 辅助脚本 | 系统自带或 `brew install python` |
| requests | 可灵API | `pip3 install requests` |

## 可灵 API 配置（可选）

如需可灵生成视频：

```bash
export KLING_API_KEY="你的Key"
export KLING_SECRET_KEY="你的Secret"
```

申请地址：https://www.klingai.com/ → 开发者 → API管理

## 使用方式

告诉你的 AI 助手：

> **"帮我做一条[主题]短视频"**

或直接使用脚本：

```bash
# 文案时长检查
python3 scripts/pipeline.py timing-check 180

# 文案切分镜
python3 scripts/pipeline.py split-script script.txt

# 调用可灵
python3 scripts/kling_gen.py generate --prompt "..." --duration 5

# 查询任务
python3 scripts/kling_gen.py check <task_id>
```

## 文件结构

```
video-script-pipeline/
├── SKILL.md                       ← 主定义
├── scripts/
│   ├── pipeline.py                ← 文案分析/切分/时长估算
│   └── kling_gen.py               ← 可灵API调用
└── references/
    └── optimization-checklist.md  ← 优化检查清单
```

## 卸载

```bash
rm -rf ~/.openclaw/workspace/skills/video-script-pipeline
```

## 工作流

```
① 找参照 → ② 三轮优化 → ③ 分镜提示词 
  → ③.5 用户确认 → ④ 可灵生成 → ⑤ ffmpeg合成
```

## 注意事项

- 可灵API有成本，每次约 0.3-1 元
- 不包含配音（需额外TTS）
- ffmpeg 是必需依赖