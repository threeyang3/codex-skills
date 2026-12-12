# 同一份阅读清单的几种用法

## 在源笔记中定义列表锚点

假设源笔记为 `书评/译本比较.md`。在文件开头保留 YAML 属性，标签列表不加井号，布尔值保持布尔类型。给整个列表设置块 ID 时，用空行分开列表和 ID。

```markdown
---
aliases: [译本对读]
tags: [阅读/翻译]
reviewed: false
related:
  - "[[资料/出版年表]]"
---

## 待查段落

- 核对序言中的译者说明
- 对照第二章的地名

^check-passages
```

## 在另一篇笔记中复用

下例将别名放在表格中，竖线前保留一个反斜杠。提示块中的 `-` 表示默认折叠，换成 `+` 表示默认展开。嵌入保留源笔记中的列表，无需维护两份文本。

```markdown
| 主题 | 来源 |
| --- | --- |
| 版本 | [[书评/译本比较#待查段落\|查阅原文]] |

> [!question]- 还有哪些段落待核对？
> ![[书评/译本比较#^check-passages]]
```

只需展示附件的一部分时，可用 `![[资料/校样.pdf#page=8]]` 指定 PDF 页，或用 `![[书目.base#待核对]]` 指定已有视图。核对库内实际路径和目标名称。

更多语法见 Obsidian 的[内部链接](https://help.obsidian.md/links)、[嵌入](https://help.obsidian.md/embeds)、[属性](https://help.obsidian.md/properties)和[提示块](https://help.obsidian.md/callouts)。
