# 从问题连到笔记中的具体章节

假定库中存在 `书评/译本比较.md` 及“待查段落”标题。将以下 JSON 保存为 `.canvas` 文件即可描述一个分组、一个问题和一个章节预览。示例中的文件路径与标题需要换成真实目标。

```json
{
  "nodes": [
    {"id":"review","type":"group","x":-40,"y":-60,"width":720,"height":270,"label":"版本核对","color":"5"},
    {"id":"question","type":"text","x":0,"y":20,"width":270,"height":120,"text":"**需要核对什么？**\n对照原文中的 \"River Road\" 与译名。"},
    {"id":"passages","type":"file","x":350,"y":0,"width":290,"height":170,"file":"书评/译本比较.md","subpath":"#待查段落"}
  ],
  "edges": [
    {"id":"lookup","fromNode":"question","fromSide":"right","toNode":"passages","toSide":"left","toEnd":"arrow","label":"参见"}
  ]
}
```

- `subpath` 从 `#` 开始。若目标是段落，可换成对应的块锚点，例如 `#^check-passages`。
- 组的矩形覆盖两个节点，节点坐标仍相对于整张白板。移动整组时要同步平移其中的节点。设置组背景图时用 `background` 存路径，`backgroundStyle` 可选 `cover`、`ratio` 或 `repeat`。
- 无向关联可把两端设为 `none`，双向关联则两端都设为 `arrow`。删除节点时检查所有入边和出边，避免留下悬空引用。
