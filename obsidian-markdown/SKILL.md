---
name: obsidian-markdown
description: 处理 Obsidian 笔记特有的双链、嵌入、块引用、属性或提示块。普通 Markdown 和其他产品的标签不触发。
---

# Obsidian 笔记格式

沿用当前库的路径、链接风格和属性类型。保留已有别名、锚点和插件字段。按内容需要选用以下语法，不默认添加元数据、嵌入或提示块。

- 库内双链可写 `[[笔记#章节|显示文本]]`。别名放在显示位置，如 `[[文件名|别名]]`，目标仍指向真实笔记。块引用 `[[笔记#^block-id]]` 依赖原文中稳定的 `^block-id`。
- 表格前留空行，单元格内写 `[[文件名\|别名]]`。新增标签避免空格和纯数字。
- 嵌入使用 `![[图.png|320]]` 或 `![[笔记#章节]]`。
- 属性中的双链需要引号，例如 `author: "[[人物]]"`。提示块以 `> [!note]` 起头。

只改涉及的内容。改动链接时核对实际目标，仅有渲染需求时才检查阅读视图。处理列表锚点、表格别名、媒体嵌入或折叠提示时参阅[笔记示例](references/syntax.md)。

改编自 [Obsidian Skills](https://github.com/obsidianmd/obsidian-skills/tree/9c9560a870fd490b0e1a847f2c8401a50e2d931d/plugins/obsidian/skills/obsidian-markdown)，保留 [MIT 许可](LICENSE)。
