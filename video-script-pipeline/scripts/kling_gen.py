#!/usr/bin/env python3
"""
可灵Kling API 视频生成调用脚本

用法:
  python3 kling_gen.py generate --prompt "..." [--duration 5] [--model "kling-v1.6"]
  python3 kling_gen.py check <task_id>         # 查询任务状态
  python3 kling_gen.py list                     # 列出生成记录

环境变量:
  KLING_API_KEY     — 可灵API Key
  KLING_SECRET_KEY  — 可灵Secret Key
"""

import os
import sys
import json
import hashlib
import hmac
import time
import uuid
import requests

BASE_URL = "https://api.klingai.com"
DEFAULT_MODEL = "kling-v1.6"


def sign(key, secret, method, path, params, body=""):
    """可灵API签名算法"""
    timestamp = str(int(time.time()))
    headers = {
        "Content-Type": "application/json",
        "ak": key,
        "timestamp": timestamp,
    }

    # 构建待签名字符串
    sorted_params = sorted(params.items(), key=lambda x: x[0])
    param_str = "&".join([f"{k}={v}" for k, v in sorted_params])
    sign_str = f"{method}\n{path}\n{param_str}\n{body}\n{timestamp}"

    # HMAC-SHA256签名
    mac = hmac.new(secret.encode(), sign_str.encode(), hashlib.sha256)
    sign = mac.hexdigest()

    headers["signature"] = sign
    return headers


def get_headers(method, path, params=None, body=None):
    key = os.environ.get("KLING_API_KEY")
    secret = os.environ.get("KLING_SECRET_KEY")
    if not key or not secret:
        print("❌ 请设置 KLING_API_KEY 和 KLING_SECRET_KEY 环境变量")
        sys.exit(1)
    return sign(key, secret, method, BASE_URL + path, params or {}, body or "")


def generate_video(prompt, model=DEFAULT_MODEL, duration=5, image=None):
    """提交视频生成任务"""
    url = f"{BASE_URL}/v1/videos/generations"
    data = {
        "model_name": model,
        "prompt": prompt,
        "duration": duration,
        "cfg_scale": 0.5,
    }
    if image:
        # 图生视频
        import base64
        with open(image, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        data["image"] = f"data:image/png;base64,{b64}"
        data["mode"] = "img2video"

    headers = get_headers("POST", "/v1/videos/generations", {}, json.dumps(data))
    headers["Content-Type"] = "application/json"

    print(f"🎬 提交生成任务: {prompt[:50]}...")
    resp = requests.post(url, headers=headers, json=data)
    result = resp.json()

    if result.get("code") == 0:
        task_id = result["data"]["task_id"]
        print(f"✅ 任务已提交，task_id: {task_id}")
        return task_id
    else:
        print(f"❌ 提交失败: {result}")
        return None


def check_task(task_id):
    """查询生成任务状态"""
    url = f"{BASE_URL}/v1/videos/generations/{task_id}"
    headers = get_headers("GET", f"/v1/videos/generations/{task_id}")
    resp = requests.get(url, headers=headers)
    result = resp.json()

    if result.get("code") == 0:
        data = result["data"]
        status = data.get("task_status", "unknown")
        print(f"📊 任务 {task_id}: {status}")
        if status == "succeed":
            videos = data.get("videos", [])
            for v in videos:
                print(f"  🎞️  {v.get('url', '')}")
        elif status == "failed":
            print(f"  ❌ 失败原因: {data.get('message', 'unknown')}")
        return data
    else:
        print(f"❌ 查询失败: {result}")
        return None


def wait_and_download(task_id, poll_interval=10, max_wait=120):
    """轮询等待生成完成"""
    import time
    waited = 0
    while waited < max_wait:
        data = check_task(task_id)
        if not data:
            return None
        status = data.get("task_status", "unknown")
        if status == "succeed":
            videos = data.get("videos", [])
            for i, v in enumerate(videos):
                url = v.get("url", "")
                if url:
                    r = requests.get(url)
                    filename = f"clip_{task_id[-8:]}_{i+1}.mp4"
                    with open(filename, "wb") as f:
                        f.write(r.content)
                    print(f"💾 已下载: {filename}")
            return filename
        elif status == "failed":
            return None
        print(f"⏳ 等待中... ({waited}s)")
        time.sleep(poll_interval)
        waited += poll_interval
    print("⏰ 超时，请手动查询: python3 kling_gen.py check " + task_id)
    return None


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    action = sys.argv[1]

    if action == "generate":
        import argparse
        parser = argparse.ArgumentParser()
        parser.add_argument("--prompt", required=True)
        parser.add_argument("--duration", type=int, default=5)
        parser.add_argument("--model", default=DEFAULT_MODEL)
        parser.add_argument("--image", help="参考图片路径")
        parser.add_argument("--wait", action="store_true", help="等待生成完成")
        args = parser.parse_args(sys.argv[2:])

        tid = generate_video(args.prompt, args.model, args.duration, args.image)
        if tid and args.wait:
            wait_and_download(tid)

    elif action == "check":
        if len(sys.argv) < 3:
            print("❌ 用法: python3 kling_gen.py check <task_id>")
            sys.exit(1)
        check_task(sys.argv[2])

    elif action == "wait":
        if len(sys.argv) < 3:
            print("❌ 用法: python3 kling_gen.py wait <task_id>")
            sys.exit(1)
        wait_and_download(sys.argv[2])

    elif action == "list":
        print("⚠️  可灵API的list接口需查看文档，当前版本暂未实现")

    else:
        print(f"❌ 未知操作: {action}")
        print(__doc__)
