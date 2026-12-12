# 库内查询与调试

以下命令彼此独立。把示例库名、路径和选择器换成当前目标。运行前确认可在后台操作。

## 定位同名笔记

`file=` 按库内链接解析名称。多个目录有同名笔记时，先搜索，再用含扩展名的 `path=` 读取目标。搜索范围由目标库的索引决定。

```sh
obsidian vault="读书测试库" search query="译本差异" limit=5
obsidian vault="读书测试库" read path="书评/译本比较.md"
obsidian vault="读书测试库" backlinks path="书评/译本比较.md"
```

## 修改已有属性

用户要求更新属性时，先核对当前值和类型。下面的命令将已有文本属性改为“已校对”，再回读确认。批量修改时避免用当前活动文件作隐式目标。

```sh
obsidian vault="读书测试库" property:set path="书评/译本比较.md" name="进度" value="已校对"
obsidian vault="读书测试库" read path="书评/译本比较.md"
```

## 查日记任务和插件样式

`daily`、`todo` 等开关单独写。检查插件显示问题时，可先对真实存在的选择器核对文本与样式。只获取与问题相关的片段，避免输出整库内容或完整控制台日志。

```sh
obsidian vault="读书测试库" tasks daily todo
obsidian vault="读书测试库" dev:dom selector=".review-summary" text
obsidian vault="读书测试库" dev:css selector=".review-summary" prop=color
obsidian vault="读书测试库" dev:console level=error
```
