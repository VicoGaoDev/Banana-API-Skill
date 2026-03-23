---
name: banana-api-image
description: Generate or edit images via Nano Banana (gemini-2.5-flash-image-preview). Supports text-to-image and image-to-image with base64 I/O. API from 580.AI.
version: 1.0
author: Vico
homepage: https://580ai.apifox.cn/nano_banana
metadata:
  {
    "openclaw":
      {
        "emoji": "🍌",
        "requires": { "env": ["NANO_BANANA_API_KEY"] },
        "primaryEnv": "NANO_BANANA_API_KEY",
      },
  }
---

# 图生图生成器 (Nano Banana)

## 什么时候用我
- 用户发送文字提示词要求生成图片（文生图）
- 用户回复一张图片 + 文字提示词，要求基于参考图修改（图生图）
- 指令含 #img2img、生成类似、参考这张图、画一张、生成图片等
- 提到 banana、生图等关键词

## API Key 配置

`NANO_BANANA_API_KEY` 环境变量（必填），`NANO_BANANA_BASE_URL`（可选，默认 `https://nanoapi.poloai.top`）。

**方式一：openclaw.json（推荐）**

在 `~/.openclaw/openclaw.json` 中配置：

```json5
{
  skills: {
    entries: {
      "banana-api-image": {
        enabled: true,
        apiKey: "sk-你的key",
        env: {
          NANO_BANANA_API_KEY: "sk-你的key"
        }
      }
    }
  }
}
```

**方式二：系统环境变量**

```bash
# Linux / macOS
export NANO_BANANA_API_KEY="sk-你的key"
```

```powershell
# Windows PowerShell
$env:NANO_BANANA_API_KEY="sk-你的key"
```

## API 信息

- **模型**: gemini-2.5-flash-image-preview (Nano Banana)
- **接口地址**: `POST {BASE_URL}/v1beta/models/gemini-2.5-flash-image-preview:generateContent`
- **文档**: https://580ai.apifox.cn/nano_banana

## 使用脚本

脚本位于 [scripts/nano_banana.py](scripts/nano_banana.py)，纯 Python 标准库实现，无需额外依赖。

### 文生图（纯提示词，无输入图片）

```bash
python scripts/nano_banana.py "一只可爱的小猫坐在月亮上" -o output.png
```

### 图生图（参考图 + 提示词）

输入图片支持三种格式：文件路径、data URI、纯 base64 字符串。

```bash
python scripts/nano_banana.py "把帽子改成红色" -i input.png -o output.png
```

### 输出 base64 到 stdout（不保存文件）

```bash
python scripts/nano_banana.py "画一只柴犬"
```

### 参数说明

| 参数 | 说明 |
|------|------|
| `prompt`（必填） | 文字提示词 |
| `-i` / `--image` | 输入图片：文件路径 / `data:image/xxx;base64,...` / 纯 base64 |
| `-o` / `--output` | 输出文件路径，不指定则 base64 输出到 stdout |
| `--ratio` | 图片比例：`1:1`、`16:9`、`9:16`、`4:3`、`3:4`（默认 `1:1`） |
| `--size` | 图片尺寸（默认 `4K`） |

### 脚本内部流程

1. 若传入图片文件，自动读取并转为 base64；若为 data URI 自动去前缀
2. 构造请求体：有图片时 `parts` 含 `inlineData` + `text`，无图片时只含 `text`
3. POST 请求到 API，解析响应中 `candidates[0].content.parts[0].inlineData`
4. 指定 `-o` 时将 base64 解码保存为图片文件；否则输出纯 base64 到 stdout

## 注意事项

1. **环境变量**: 使用前必须设置 `NANO_BANANA_API_KEY`，否则脚本会报错退出
2. **无需额外依赖**: 脚本仅使用 Python 标准库（urllib, json, base64），兼容 Python 3.7+
3. **图片大小**: base64 数据量较大，确保请求体不超过 API 限制
4. **错误处理**: 脚本会检查 HTTP 错误、`candidates` 为空、`finishReason` 异常等情况
5. **Token 消耗**: 调用完成后 stderr 会输出 token 用量
6. **提示词语言**: 支持中文和英文提示词
