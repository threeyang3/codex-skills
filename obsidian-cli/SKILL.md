---
name: obsidian-cli
description: 需要通过运行中的 Obsidian 查询索引、处理库内链接、执行应用命令或调试插件时使用。普通笔记读写可直接操作文件。
---

# Obsidian 命令

针对已运行且已启用官方 CLI 的实例。指定库时把 `vault="库名"` 放在命令名前的第一个参数位置，`--json` 等输出选项放在命令名后。省略库名时可能命中当前目录所属库或最近获得焦点的库。用含扩展名的库内相对路径 `path=` 精确定位，别用别名或活动文件代替。

```sh
obsidian vault="示例库" search query="关键词" limit=10
obsidian vault="示例库" backlinks path="资料/示例.md"
obsidian vault="测试库" dev:errors
```

- 复用同版本已核实的用法。参数不明或行为异常时再查本机帮助。读命令输出中的错误，不能仅凭退出码为零断定成功。
- 正文作为参数数据传入。`content=` 会把 `\n` 和 `\t` 转成换行和制表符。含 `\theta`、`C:\notes` 等字面反斜杠或正文很长时直接写文件，保留原编码和已有内容。
- 改名和移动优先用 `rename`、`move` 并核对链接。名称含点时写全扩展名。未开启自动更新链接可能弹窗等待，无法保证后台执行时先做只读核对。不要依赖 `silent` 或主动打开笔记。
- 调试插件优先使用隔离库，按需选择 `plugin:reload`、`dev:dom`、`dev:console` 或 `dev:screenshot`。只读取调试信息时不重载插件。

改属性、核对任务或排查样式时可用[命令示例](references/commands.md)。其他参数按当前版本的 `obsidian help` 和 [Obsidian CLI 文档](https://help.obsidian.md/cli) 核实。

改编自 [Obsidian Skills](https://github.com/obsidianmd/obsidian-skills/tree/9c9560a870fd490b0e1a847f2c8401a50e2d931d/plugins/obsidian/skills/obsidian-cli)，保留 [MIT 许可](LICENSE)。
