---
name: eagle
description: 在用户指定的 Eagle 素材库中查找、整理、导入或标记素材，管理文件夹和标签。仅用于明确涉及 Eagle 的操作。
---

# Eagle 素材库

使用已经运行的 Eagle 与已启用的 Eagle MCP 插件。先查本机工具支持的命令与参数，按需查阅同一工具目录的 `references/`。未连接时说明缺少的服务，避免自行打开窗口。

```sh
cli="$HOME/.local/share/codex-skill-tools/eagle/scripts/eagle-api-cli.js"
node "$cli" list
node "$cli" help item_get
node "$cli" call item_get --json '{"limit":10}'
```

查询时核对库、文件夹范围与分页。名称可能重复，批量改动前用稳定的项目 ID 确认命中项，区分追加标签与替换原值。将用户给出的名称和路径序列化为 JSON。变更后读回结果，区分成功、跳过和失败项。删除、覆盖或跨库操作以本次授权为限。
