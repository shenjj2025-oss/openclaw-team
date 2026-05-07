# 🔐 密钥备份 (2026-05-07)

## 文件说明
- `config.yaml.raw` — 包含 DeepSeek API Key
- `openclaw.json.raw` — 包含所有 Telegram Bot Token + 各平台 API Key
- `openclaw-wrapper.sh.raw` — 包含 DeepSeek API Key

## 安全提示
- 仓库本身有 .gitignore 排除这些文件（以 `.raw` 结尾的文件不受影响）
- **收到后建议从本地删除这些 .raw 文件**，不要在 main 分支保留
- 如需恢复，直接从 backup 分支下载即可
