---
name: json-canvas
description: 创建、修改或校验 JSON Canvas 1.0 的 .canvas 文件，包括 Obsidian 白板。普通流程图或思维导图无需采用此格式。
---

# JSON Canvas

保留已有节点 ID、手工布局、层叠顺序和未知扩展字段。节点左上角由 `x`、`y` 定位，尺寸用 `width`、`height`。组背景放在其内容之前。坐标允许负值。

- `nodes` 中的 `text`、`file`、`link` 节点分别提供同名文本、库内路径和 `url` 字段。分组用 `group`。文件子路径用 `subpath`。
- `edges` 的 `fromNode`、`toNode` 指向存在的节点。端点边用 `top`、`bottom`、`left` 或 `right`，箭头用 `none` 或 `arrow`。
- 节点及边的 ID 用唯一字符串。预设颜色为字符串 `"1"` 到 `"6"`，自定义色使用十六进制。

写入后回读 JSON，验证引用和更改范围。可查阅 [示例](references/EXAMPLES.md) 与 [格式规范](https://jsoncanvas.org/spec/1.0/)。
