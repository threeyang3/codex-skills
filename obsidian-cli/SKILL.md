---
name: obsidian-cli
description: 需要通过运行中的 Obsidian 查询索引、处理库内链接、执行应用命令或调试插件时使用。普通笔记读写可直接操作文件。
---

# Obsidian 命令

针对已运行且已启用 CLI 的实例。确认目标库，优先将 `vault="库名"` 作为首个参数，否则可能命中最近获得焦点的库。用库内相对路径 `path=` 精确定位，避免同名笔记或误用活动文件。

```sh
obsidian vault="示例库" search query="关键词" limit=10
obsidian vault="示例库" backlinks path="资料/示例.md"
obsidian vault="测试库" dev:errors
```

根据已安装版本的帮助核对参数。涉及改名或移动时检查链接更新。调试插件优先使用隔离库，按需要选择 `plugin:reload`、`dev:dom`、`dev:console` 或 `dev:screenshot`。只读取调试信息时不重载插件。遵守当前环境的窗口限制，`silent` 不能保证应用不会激活。

改属性、核对任务或排查样式时可用[命令示例](references/commands.md)。其他参数按当前版本的 `obsidian help` 和 [Obsidian CLI 文档](https://help.obsidian.md/cli) 核实。
