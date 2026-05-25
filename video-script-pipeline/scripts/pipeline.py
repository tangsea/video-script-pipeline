#!/usr/bin/env python3
"""
短视频脚本→分镜→合成 辅助工具
用法: python3 pipeline.py <action> [args]

Actions:
  timing-check <wordcount> <speed>  — 按语速计算时长
  split-script <file> <segment_sec> — 按时长切分脚本为分镜单元
  estimate-total <segments_file>    — 估算总视频时长
"""

import sys
import json
import math

# 默认语速（字/秒）
DEFAULT_SPEED = 4.0


def timing_check(word_count, speed=DEFAULT_SPEED):
    """计算文案所需时长"""
    duration = word_count / speed
    print(f"📝 文案字数: {word_count}")
    print(f"🗣️  语速: {speed} 字/秒")
    print(f"⏱️  预估时长: {duration:.1f} 秒 ({duration/60:.1f} 分钟)")
    if 30 <= duration <= 60:
        print("✅ 时长在推荐范围 (30-60秒)")
    elif duration < 20:
        print("⚠️  偏短 (<20秒)，考虑扩充内容")
    elif duration > 90:
        print("⚠️  偏长 (>90秒)，考虑精简或分集")
    return duration


def split_script(words, segment_sec=10, speed=DEFAULT_SPEED):
    """按秒数将文案切分为分镜单元"""
    words_per_segment = int(segment_sec * speed)
    segments = []
    for i in range(0, len(words), words_per_segment):
        segment_words = words[i:i+words_per_segment]
        segments.append(" ".join(segment_words))
    return segments


def load_script(path):
    """从文件或stdin加载文案"""
    if path == "-":
        text = sys.stdin.read()
    else:
        with open(path, "r") as f:
            text = f.read()
    return text


def clean_text(text):
    """清理文本：去空行、合并"""
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    return " ".join(lines)


def estimate_total(segments):
    """估算所有分镜总时长"""
    total_words = 0
    for i, seg in enumerate(segments):
        wc = len(seg)
        total_words += wc
        t = wc / DEFAULT_SPEED
        print(f"  分镜{i+1}: {wc}字 ≈ {t:.1f}秒 — {seg[:40]}...")
    total_sec = total_words / DEFAULT_SPEED
    print(f"\n📊 总计: {total_words}字 ≈ {total_sec:.1f}秒 ({total_sec/60:.1f}分钟)")
    return total_sec


def check_clip_order(video_files):
    """检查视频片段命名/排序是否合理"""
    from pathlib import Path
    files = []
    for f in video_files:
        p = Path(f)
        if not p.exists():
            print(f"❌ 文件不存在: {f}")
            continue
        files.append(p.name)
    files_sorted = sorted(files)
    print("📂 片段顺序 (按名称排序):")
    for i, name in enumerate(files_sorted):
        print(f"  {i+1}. {name}")
    return files_sorted


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    action = sys.argv[1]

    if action == "timing-check":
        wc = int(sys.argv[2]) if len(sys.argv) > 2 else None
        if wc is None:
            text = load_script("-")
            wc = len(clean_text(text))
        timing_check(wc)

    elif action == "split-script":
        path = sys.argv[2] if len(sys.argv) > 2 else "-"
        seg_sec = int(sys.argv[3]) if len(sys.argv) > 3 else 10
        text = load_script(path)
        clean = clean_text(text)
        words = clean.split()
        segments = split_script(words, seg_sec)
        print(f"📦 共 {len(segments)} 个分镜 (每段约{seg_sec}秒):\n")
        for i, seg in enumerate(segments):
            print(f"--- 分镜 {i+1} ---")
            print(seg)
            print()

    elif action == "estimate-total":
        path = sys.argv[2] if len(sys.argv) > 2 else "-"
        text = load_script(path)
        clean = clean_text(text)
        words = clean.split()
        segments = [words[i:i+20] for i in range(0, len(words), 20)]
        segments = [" ".join(s) for s in segments]
        estimate_total(segments)

    elif action == "check-order":
        files = sys.argv[2:]
        if not files:
            print("❌ 请传入视频文件名列表")
            sys.exit(1)
        check_clip_order(files)

    else:
        print(f"❌ 未知操作: {action}")
        print(__doc__)
        sys.exit(1)
