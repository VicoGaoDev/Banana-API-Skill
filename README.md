# Nano Banana - AI 图片生成 Skill

基于 [580.AI](https://580ai.apifox.cn/nano_banana) 的 **gemini-2.5-flash-image-preview** 模型，支持文生图和图生图，适用于 [OpenClaw](https://github.com/nicepkg/openclaw) 平台。

## 功能

- **文生图** — 输入文字提示词，生成图片
- **图生图** — 输入参考图片 + 提示词，基于参考图修改生成
- 输入输出均为 base64，纯 Python 标准库实现，无需额外依赖

## 目录结构

```
580NanoBananaAPI/
├── README.md              # 本文件
├── SKILL.md               # OpenClaw Skill 定义（Agent 自动读取）
├── .gitignore
└── scripts/
    └── nano_banana.py     # API 调用脚本
```

## 快速开始

### 1. 配置 API Key

前往 [580.AI](https://580ai.apifox.cn) 获取 API Key，然后选择以下任一方式配置：

**方式一：openclaw.json（推荐）**

编辑 `~/.openclaw/openclaw.json`，在 `skills.entries` 中添加：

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

openclaw 会在每次 Agent 运行时自动注入该环境变量，运行结束后恢复。

**方式二：系统环境变量**

```bash
# Linux / macOS
export NANO_BANANA_API_KEY="sk-你的key"
```

```powershell
# Windows PowerShell
$env:NANO_BANANA_API_KEY="sk-你的key"
```

### 2. 使用

**文生图：**

```bash
python scripts/nano_banana.py "一只可爱的小猫坐在月亮上，水彩风格" -o output.png
```

**图生图：**

```bash
python scripts/nano_banana.py "把帽子改成红色" -i input.png -o output.png
```

**输出 base64 到 stdout（不保存文件）：**

```bash
python scripts/nano_banana.py "画一只柴犬"
```

## 参数说明

| 参数 | 说明 |
|------|------|
| `prompt`（必填） | 文字提示词，支持中文和英文 |
| `-i` / `--image` | 输入图片：文件路径 / `data:image/xxx;base64,...` / 纯 base64 |
| `-o` / `--output` | 输出文件路径，不指定则 base64 输出到 stdout |
| `--ratio` | 图片比例：`1:1`、`16:9`、`9:16`、`4:3`、`3:4`（默认 `1:1`） |
| `--size` | 图片尺寸（默认 `4K`） |

## 环境变量

| 变量名 | 必填 | 说明 | 配置方式 |
|--------|------|------|----------|
| `NANO_BANANA_API_KEY` | 是 | 580.AI 的 API Key（格式 `sk-xxx`） | openclaw.json 或系统环境变量 |
| `NANO_BANANA_BASE_URL` | 否 | 自定义 API 地址（默认 `https://nanoapi.poloai.top`） | 系统环境变量 |

## 系统要求

- Python 3.7+
- 无第三方依赖（仅使用标准库）

## API 文档

- 接口文档：https://580ai.apifox.cn/nano_banana
- 模型：gemini-2.5-flash-image-preview (Nano Banana)

## License

MIT
