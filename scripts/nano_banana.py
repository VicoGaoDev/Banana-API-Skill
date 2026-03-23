"""
Nano Banana API - 图片生成脚本
支持文生图（纯提示词）和图生图（参考图 + 提示词）
输入输出均为 base64
"""

import argparse
import base64
import json
import mimetypes
import os
import re
import sys
import urllib.request
import urllib.error
from typing import Dict, List, Optional, Tuple

BASE_URL = os.environ.get("NANO_BANANA_BASE_URL", "https://nanoapi.poloai.top")
API_KEY = os.environ.get("NANO_BANANA_API_KEY", "")
ENDPOINT = "{}/v1beta/models/gemini-2.5-flash-image-preview:generateContent".format(BASE_URL)

MIME_MAP = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".bmp": "image/bmp",
}

EXT_MAP = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/webp": ".webp",
    "image/gif": ".gif",
    "image/bmp": ".bmp",
}


def image_to_base64(image_input):
    # type: (str) -> Tuple[str, str]
    """
    将图片转为 (mime_type, base64_data)。
    image_input 可以是：
      - 文件路径
      - data:image/xxx;base64,... 格式的 data URI
      - 纯 base64 字符串
    """
    match = re.match(r"^data:(image/\w+);base64,(.+)$", image_input, re.DOTALL)
    if match:
        return match.group(1), match.group(2).strip()

    if os.path.isfile(image_input):
        ext = os.path.splitext(image_input)[1].lower()
        mime = MIME_MAP.get(ext, mimetypes.guess_type(image_input)[0] or "image/png")
        with open(image_input, "rb") as f:
            return mime, base64.b64encode(f.read()).decode("utf-8")

    return "image/png", image_input.strip()


def build_request_body(
    prompt,          # type: str
    image_input=None,  # type: Optional[str]
    aspect_ratio="1:1",  # type: str
    image_size="4K",     # type: str
):  # type: (...) -> Dict
    parts = []

    if image_input:
        mime_type, b64_data = image_to_base64(image_input)
        parts.append({"inlineData": {"mimeType": mime_type, "data": b64_data}})

    parts.append({"text": prompt})

    return {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": {
            "responseModalities": ["IMAGE"],
            "imageConfig": {
                "aspectRatio": aspect_ratio,
                "imageSize": image_size,
            },
        },
    }


def call_api(body):
    # type: (Dict) -> Dict
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        ENDPOINT,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Authorization": API_KEY,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body_text = e.read().decode("utf-8", errors="replace")
        print(f"HTTP Error {e.code}: {body_text}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"URL Error: {e.reason}", file=sys.stderr)
        sys.exit(1)


def parse_response(response):
    # type: (Dict) -> Tuple[str, str]
    """返回 (mime_type, base64_data)"""
    candidates = response.get("candidates")
    if not candidates:
        print(f"API error: no candidates. Response: {json.dumps(response, ensure_ascii=False)}", file=sys.stderr)
        sys.exit(1)

    candidate = candidates[0]
    finish_reason = candidate.get("finishReason", "")
    if finish_reason != "STOP":
        print(f"Warning: finishReason={finish_reason}", file=sys.stderr)

    parts = candidate.get("content", {}).get("parts", [])
    for part in parts:
        inline = part.get("inlineData")
        if inline:
            return inline["mimeType"], inline["data"]

    print("API error: no image in response parts.", file=sys.stderr)
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Nano Banana 图片生成")
    parser.add_argument("prompt", help="文字提示词")
    parser.add_argument("-i", "--image", default=None, help="输入图片：文件路径 / data URI / 纯 base64")
    parser.add_argument("-o", "--output", default=None, help="输出文件路径（不指定则输出 base64 到 stdout）")
    parser.add_argument("--ratio", default="1:1", help="图片比例: 1:1, 16:9, 9:16, 4:3, 3:4 (default: 1:1)")
    parser.add_argument("--size", default="4K", help="图片尺寸 (default: 4K)")
    args = parser.parse_args()

    if not API_KEY:
        print("Error: 请设置环境变量 NANO_BANANA_API_KEY（你的 580.AI API Key）", file=sys.stderr)
        sys.exit(1)

    body = build_request_body(args.prompt, args.image, args.ratio, args.size)

    print("Calling Nano Banana API...", file=sys.stderr)
    response = call_api(body)

    usage = response.get("usageMetadata", {})
    print(
        f"Done. tokens: prompt={usage.get('promptTokenCount', '?')}, "
        f"total={usage.get('totalTokenCount', '?')}",
        file=sys.stderr,
    )

    mime_type, b64_data = parse_response(response)

    if args.output:
        ext = EXT_MAP.get(mime_type, ".png")
        out_path = args.output
        if not os.path.splitext(out_path)[1]:
            out_path += ext
        img_bytes = base64.b64decode(b64_data)
        with open(out_path, "wb") as f:
            f.write(img_bytes)
        print(f"Image saved: {out_path} ({len(img_bytes)} bytes)", file=sys.stderr)
    else:
        sys.stdout.write(b64_data)


if __name__ == "__main__":
    main()
