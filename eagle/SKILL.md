---
name: eagle
description: 在用户指定的 Eagle 素材库中查找、整理、导入或标记素材，管理文件夹和标签。仅用于明确涉及 Eagle 的操作。
---

# Eagle 素材库

使用已经运行的 Eagle 与已启用的 Eagle MCP 插件。复用同版本已核实的命令，参数不明时再查 `list`、`help` 或工具目录下的 `references/`。前两者只读本地命令定义，不能证明服务已连接。调用前核对 `--server` 和 `EAGLE_SERVER_URL`，本机操作应指向预期的回环地址。未连接时说明缺口，避免自行打开窗口。

```sh
cli="$HOME/.local/share/codex-skill-tools/eagle/scripts/eagle-api-cli.js"
node "$cli" list
node "$cli" help item_get
node "$cli" call item_get --json '{"limit":10}'
```

查询时核对当前库、文件夹范围与分页。名称可能重复，批量改动前用稳定的素材 ID 核对命中项。将名称和路径序列化为 JSON。给指定素材增删标签用 `item_add_tags`、`item_remove_tags`，避免覆盖原有标签或改动全库标签。复用仍覆盖目标和操作的授权，删除、覆盖或跨库操作以本次授权为限。按批读回变更，区分成功、跳过和失败项。
