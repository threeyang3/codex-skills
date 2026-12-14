---
name: json-canvas
description: 创建、修改或校验 JSON Canvas 1.0 的 .canvas 文件，包括 Obsidian 白板。普通流程图或思维导图无需采用此格式。
---

# JSON Canvas

保留已有节点 ID、手工布局、层叠顺序和未知扩展字段。节点左上角由 `x`、`y` 定位，尺寸用 `width`、`height`。坐标和尺寸用整数，坐标允许负值。组背景放在其内容之前。

- `nodes` 内各节点用 `type` 指定类型。`text` 节点的内容写入 `text`，`file` 节点的库内路径写入 `file`，`link` 节点的地址写入 `url`。分组用 `group`。
- `edges` 的 `fromNode`、`toNode` 指向存在的节点。端点位置 `fromSide`、`toSide` 可用 `top`、`bottom`、`left` 或 `right`。箭头 `fromEnd`、`toEnd` 可用 `none` 或 `arrow`。
- 节点及边的 ID 用唯一字符串。预设颜色为字符串 `"1"` 到 `"6"`，自定义色使用十六进制。

按实际换行安排中文节点的宽高。用 JSON 序列化器处理正文、路径内的引号和换行，直接写入 `.canvas` 文件。不要经过 Obsidian CLI 的 `content=`，它会再次解释转义字符。

写入后回读 JSON，验证 ID、边的端点和更改范围。文件子路径、分组、箭头示例见[白板示例](references/example.md)，其他字段见 [JSON Canvas 1.0](https://jsoncanvas.org/spec/1.0/)。

改编自 [Obsidian Skills](https://github.com/obsidianmd/obsidian-skills/tree/9c9560a870fd490b0e1a847f2c8401a50e2d931d/plugins/obsidian/skills/json-canvas)，保留 [MIT 许可](LICENSE)。
