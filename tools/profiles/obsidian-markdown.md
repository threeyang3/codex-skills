---
name: obsidian-markdown
description: 处理 Obsidian 笔记特有的双链、嵌入、块引用、属性或提示块。普通 Markdown 和其他产品的标签不触发。
---

# Obsidian 笔记格式

沿用当前库的路径、链接风格和属性类型。保留已有别名、锚点和插件字段。按内容需要选用以下语法，不默认添加元数据、嵌入或提示块。

- 库内双链可写 `[[笔记#章节|显示文本]]`。块引用 `[[笔记#^block-id]]` 依赖原文中稳定的 `^block-id`，表格中的别名分隔符需要转义。
- 嵌入使用 `![[图.png|320]]` 或 `![[笔记#章节]]`。更多用法见 [嵌入](references/EMBEDS.md)。
- 属性中的双链需要引号，例如 `author: "[[人物]]"`。具体类型见 [属性](references/PROPERTIES.md)。
- 提示块以 `> [!note]` 起头，折叠及类型见 [提示块](references/CALLOUTS.md)。

只改涉及的内容。改动链接时核对实际目标，仅有渲染需求时才检查阅读视图。
